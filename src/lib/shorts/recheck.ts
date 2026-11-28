import { probeRendered } from "./probe";
import { runQualityChecks } from "./quality";
import type { ShortsStore } from "./db";

export async function recheckShort(store: ShortsStore, videoId: string, now = new Date()) {
  const video = store.getVideo(videoId);
  if (!video) return { ok: false as const, message: "Video not found." };
  if (!video.filePath) return { ok: false as const, message: video.error || "There is no rendered file to recheck." };
  const probe = await probeRendered(video.filePath, video.captionsPath);
  const quality = runQualityChecks({
    probe,
    narration: video.script,
    title: video.title,
    description: video.description,
    disclosure: video.disclosure,
    assets: [
      {
        kind: "generated",
        license: "original-generated",
        commercialUse: true,
        source: "FFmpeg frames drawn on this computer. No stock clips and no music bed.",
      },
    ],
    duplicate: false,
    repetitive: false,
    scriptAccepted: video.script.length > 40,
    scriptReason: video.script.length > 40 ? undefined : "The stored script is too thin.",
    hasMusic: false,
  });
  let status = video.status;
  if (status === "failed") {
    store.transition(videoId, "quality_check");
    status = "quality_check";
  }
  if (!quality.passed) {
    if (status === "quality_check" || status === "approved" || status === "paused") {
      store.transition(videoId, "failed", { quality, error: quality.summary });
    } else {
      store.saveFields(videoId, { quality, error: quality.summary });
    }
    store.enqueue(videoId, "blocked", quality.summary, now);
    store.addTask({
      agent: "quality",
      task: "Recheck",
      channelId: video.channelId,
      videoId,
      startedAt: now.toISOString(),
      completedAt: now.toISOString(),
      tools: ["ffprobe", "ffmpeg"],
      success: false,
      error: quality.summary,
      nextAction: "Correct the failed checks and recheck.",
    });
    return { ok: false as const, message: quality.summary };
  }
  if (status === "quality_check" || status === "paused") store.transition(videoId, "approved", { quality, error: null });
  else store.saveFields(videoId, { quality, error: null });
  store.enqueue(videoId, "waiting_publish", "Recheck passed. Publishing stays locked until you arm it.", now);
  store.addTask({
    agent: "quality",
    task: "Recheck",
    channelId: video.channelId,
    videoId,
    startedAt: now.toISOString(),
    completedAt: now.toISOString(),
    tools: ["ffprobe", "ffmpeg"],
    success: true,
    error: null,
    nextAction: "Review the queue. Nothing was uploaded.",
  });
  return { ok: true as const, message: quality.summary };
}
