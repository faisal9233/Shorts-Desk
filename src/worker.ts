import { readFile } from "fs/promises";
import { loadEnvFile } from "./lib/shorts/env-file";
import { pollDesk } from "./lib/shorts/desk-poll";
import { pythonEngine } from "./lib/shorts/engine";
import { produceShort } from "./lib/shorts/pipeline";
import { getStore, mediaDir } from "./lib/shorts/runtime";
import { runDueJobs } from "./lib/shorts/scheduler";
import type { TopicJob, VideoRecord } from "./lib/shorts/types";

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
  const token = process.env.WORKER_TOKEN;
  if (desk && token) {
    do {
      const result = await pollDesk({ deskUrl: desk, token, renderJob: renderRemote, label: process.env.WORKER_LABEL || "windows-laptop" });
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
