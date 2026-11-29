import { readFile } from "fs/promises";
import { loadEnvFile, normalizeWorkerToken } from "./lib/shorts/env-file";
import { pollDesk } from "./lib/shorts/desk-poll";
import { pythonEngine } from "./lib/shorts/engine";
import { produceShort } from "./lib/shorts/pipeline";
import { getStore, mediaDir } from "./lib/shorts/runtime";
import { validateDeskUrl } from "./lib/shorts/worker-setup";
import { runDueJobs } from "./lib/shorts/scheduler";
import type { TopicJob, VideoRecord } from "./lib/shorts/types";
import { uploadYoutubeShort } from "./lib/shorts/youtube";

async function renderRemote(job: TopicJob) {
  const store = getStore();
  const pilot = store.listChannels().find((channel) => channel.activation === "pilot");
  if (!pilot) return { ok: false, message: "The laptop has no pilot channel, so nothing was rendered." };
  const result = await produceShort(
    store,
    { channelId: pilot.id, topic: job.topic, sourceNotes: job.sourceNotes, angle: job.angle, outDir: mediaDir() },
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
  loadEnvFile();
  const desk = process.env.DESK_URL;
  const token = normalizeWorkerToken(process.env.WORKER_TOKEN || "", { allowAssignment: true });
  if (desk) {
    if (token.length < 16) {
      console.log("WORKER_TOKEN is missing or shorter than 16 characters. Copy the Render value named WORKER_TOKEN.");
      process.exitCode = 1;
      return;
    }
    const validated = validateDeskUrl(desk);
    if (!validated.ok) {
      console.log(validated.message);
      process.exitCode = 1;
      return;
    }
    do {
      const result = await pollDesk({
        deskUrl: validated.url,
        token,
        renderJob: renderRemote,
        uploadLocal,
        label: process.env.WORKER_LABEL || "windows-laptop",
      });
      console.log(result.message);
      if (process.env.WORKER_LOOP !== "1") break;
      await new Promise((resolve) => setTimeout(resolve, 20_000));
    } while (process.env.WORKER_LOOP === "1");
    return;
  }
  const result = await runDueJobs(getStore(), pythonEngine(), mediaDir());
  console.log(result.message);
}

main().catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : "The worker stopped.");
  process.exitCode = 1;
});
