import { readFile } from "fs/promises";
import { join } from "path";
import { loadEnvFile, normalizeWorkerToken } from "./lib/shorts/env-file";
import { pythonEngine } from "./lib/shorts/engine";
import { produceShort } from "./lib/shorts/pipeline";
import { getStore, mediaDir } from "./lib/shorts/runtime";
import { readDailyTarget } from "./lib/shorts/channels";
import { resetGeneratedWork } from "./lib/shorts/reset-videos";
import { ensureWindowsStudio } from "./lib/shorts/ensure-studio";
import { validateDeskUrl } from "./lib/shorts/worker-setup";
import { writeWorkerActivity, workerActivityPath } from "./lib/shorts/worker-activity";
import { acquireWorkerLock } from "./lib/shorts/worker-lock";
import { runDeskLoop } from "./lib/shorts/worker-loop";
import type { TopicJob, VideoRecord } from "./lib/shorts/types";
import { uploadYoutubeShort } from "./lib/shorts/youtube";
import { produceKidsOnWorker } from "./lib/shorts/kids/produce";
import { diagnoseKidsHost, formatKidsDiagnosis } from "./lib/shorts/kids/windows-diagnostic";
import { readUpdateStatus } from "./lib/shorts/self-update";
import { workerRevision } from "./lib/shorts/revision";
import { KIDS_PROFILE, WHY_PROFILE, tickStudio } from "./lib/studio/studio-runner";

async function renderRemote(job: TopicJob) {
  const store = getStore();
  const pilot = store.listChannels().find((channel) => channel.activation === "pilot");
  if (!pilot) return { ok: false, message: "The laptop has no pilot channel, so nothing was rendered." };
  const result = await produceShort(
    store,
    { channelId: pilot.id, topic: job.topic, sourceNotes: job.sourceNotes, angle: job.angle, outDir: mediaDir(), deskQueued: true },
    pythonEngine(),
  );
  const videoId = "videoId" in result ? result.videoId : undefined;
  const video = videoId ? store.getVideo(videoId) : null;
  return { ok: result.ok, message: result.message, videoId, report: video ? await reportOf(video) : {} };
}

async function reportOf(video: VideoRecord) {
  return {
    title: video.title,
    topic: video.topic,
    angle: video.angle,
    script: video.script,
    description: video.description,
    tags: video.tags,
    scenes: video.scenes,
    quality: video.quality,
    durationSec: video.durationSec ?? undefined,
    width: video.width ?? undefined,
    height: video.height ?? undefined,
    thumbnailBase64: await readMaybe(video.thumbnailPath, 180_000),
    videoBase64: await readMaybe(video.filePath, 2_500_000),
    captionsText: video.captionsPath ? (await readFile(video.captionsPath, "utf8").catch(() => "")).slice(0, 100_000) : undefined,
  };
}

async function uploadLocal(input: { videoId: string; accessToken: string }) {
  const video = getStore().getVideo(input.videoId);
  if (!video) return { ok: false as const, error: "The rendered file is not on this laptop." };
  const uploaded = await uploadYoutubeShort(video, input.accessToken);
  if (!uploaded.ok) return { ok: false as const, error: uploaded.error, quota: uploaded.quota };
  return { ok: true as const, youtubeVideoId: uploaded.videoId, url: uploaded.url };
}

async function readMaybe(path: string | null, maxBytes: number) {
  if (!path) return undefined;
  try {
    const bytes = await readFile(path);
    if (bytes.length === 0 || bytes.length > maxBytes) return undefined;
    return bytes.toString("base64");
  } catch {
    return undefined;
  }
}

async function main() {
  const root = process.env.SHORTS_DESK_ROOT || process.cwd();
  if (root !== process.cwd()) process.chdir(root);
  loadEnvFile(join(root, ".env"));
  const supervised = process.env.SHORTS_WORKER_SUPERVISED === "1";
  const lock = supervised ? null : acquireWorkerLock(process.env.SHORTS_WORKER_LOCK || join(process.cwd(), "data", "worker.lock"));
  if (lock && "busy" in lock) {
    console.log("The Shorts Desk worker is already running. A second copy was not started.");
    return;
  }
  if (lock) {
    process.on("exit", () => lock.release());
    process.on("SIGINT", () => {
      lock.release();
      process.exit(0);
    });
    process.on("SIGTERM", () => {
      lock.release();
      process.exit(0);
    });
  }
  console.log(formatKidsDiagnosis(diagnoseKidsHost()));
  const desk = process.env.DESK_URL;
  const token = normalizeWorkerToken(process.env.WORKER_TOKEN || "", { allowAssignment: true });
  if (desk) {
    if (token.length < 16) {
      console.log("WORKER_TOKEN is missing or shorter than 16 characters. Copy the Render value named WORKER_TOKEN.");
      await new Promise((resolve) => setTimeout(resolve, 25_000));
      process.exitCode = 1;
      return;
    }
    const validated = validateDeskUrl(desk);
    if (!validated.ok) {
      console.log(validated.message);
      await new Promise((resolve) => setTimeout(resolve, 25_000));
      process.exitCode = 1;
      return;
    }
    let resetAck: { id: string; failures: string[] } | null = null;
    const studio = await ensureWindowsStudio(process.cwd());
    console.log(studio.piperDetail);
    console.log(studio.blenderDetail);
    await runDeskLoop({
      deskUrl: validated.url,
      token,
      renderJob: renderRemote,
      prepareKids: async (episode, options) => produceKidsOnWorker(episode, process.cwd(), options),
      reportHost: () => {
        const diagnostic = diagnoseKidsHost();
        const update = readUpdateStatus();
        return {
          ...diagnostic,
          workerCommit: workerRevision() || undefined,
          updateMessage: update.message || undefined,
        };
      },
      uploadLocal,
      label: process.env.WORKER_LABEL || "windows-laptop",
      resetAck: () => resetAck,
      readMirror: () => getStore().readOauthMirror(),
      writeMirror: (payload) => getStore().saveOauthMirror(payload),
      studioTick:
        process.env.SHORTS_STUDIO_ENGINE === "off"
          ? undefined
          : async () => {
              const root = process.env.SHORTS_DESK_ROOT || process.cwd();
              const kids = await tickStudio({ deskUrl: validated.url, token, root, profile: KIDS_PROFILE, waitFor: [WHY_PROFILE], preempt: [WHY_PROFILE] });
              // Dunya Ki Sair: a second channel with its own runs, made on the same laptop when the kids studio is not rendering.
              const why =
                process.env.SHORTS_WHY_ENGINE === "off"
                  ? ""
                  : await tickStudio({ deskUrl: validated.url, token, root, profile: WHY_PROFILE, waitFor: [KIDS_PROFILE] }).catch((error: unknown) => `Dunya Ki Sair: ${error instanceof Error ? error.message : "the check stopped."}`);
              return [kids, why].filter(Boolean).join(" ");
            },
      onHeartbeat: (body) => {
        const pilot = getStore().listChannels().find((channel) => channel.activation === "pilot");
        if (pilot && typeof body.dailyTarget === "number") {
          const parsed = readDailyTarget(body.dailyTarget);
          if (parsed.ok) getStore().setDailyTarget(pilot.id, parsed.value);
        }
        if (body.resetGeneration && resetAck?.id !== body.resetGeneration) {
          try {
            const report = resetGeneratedWork(getStore(), mediaDir());
            resetAck = { id: body.resetGeneration, failures: report.filesFailed };
          } catch (error) {
            resetAck = { id: body.resetGeneration, failures: [error instanceof Error ? error.message : "The laptop could not clear its video files."] };
          }
        }
      },
      onActivity: (state) => writeWorkerActivity(workerActivityPath(), state),
    });
    return;
  }
  console.log("DESK_URL was not loaded from .env. The worker will try again.");
  process.exitCode = 1;
}

main().catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : "The worker stopped.");
  process.exitCode = 1;
});
