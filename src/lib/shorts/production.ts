import type { ShortsStore } from "./db";
import { internalSourceNote } from "./script";
import type { Angle, TopicJob, VideoRecord } from "./types";
import { ANGLES } from "./types";
import { reopenGenerationCaps } from "./generation-cap";
import { workerLink } from "./worker-link";

export function productionRequest(input: { topic: string; sourceNotes?: string | null; angle?: string | null }) {
  const topic = input.topic.replace(/\s+/g, " ").trim();
  if (topic.length < 12) return { ok: false as const, message: "Use a specific topic, at least 12 characters." };
  if (topic.length > 180) return { ok: false as const, message: "Keep the topic under 180 characters." };
  const supplied = (input.sourceNotes || "").replace(/\s+/g, " ").trim();
  const sourceNotes = supplied || internalSourceNote(topic);
  if (supplied && supplied.length < 40) {
    return { ok: false as const, message: "An optional note needs at least 40 characters, or leave it empty." };
  }
  const angle = ANGLES.find((item) => item === input.angle) ?? null;
  return { ok: true as const, topic, sourceNotes, angle: angle as Angle | null };
}

export type ProductionPhase = "queued" | "creating" | "ready" | "failed";

export function describeProduction(input: { job: TopicJob | null; video: VideoRecord | null; workerOnline: boolean }) {
  const { job, video, workerOnline } = input;
  if (!job && !video) return null;
  const title = video?.title || job?.topic || "Short";
  const videoId = video?.id || job?.resultVideoId || null;
  const playable = Boolean(video?.filePath);
  if (job?.status === "pending") {
    return {
      phase: "queued" as const,
      title,
      videoId,
      playable: false,
      message: workerOnline
        ? "Your Short is queued. The laptop will create it next."
        : "Your Short is queued. It will start when the laptop worker is online.",
    };
  }
  if (job?.status === "claimed" || video?.status === "rendering" || video?.status === "production" || video?.status === "script_ready" || video?.status === "quality_check") {
    return {
      phase: "creating" as const,
      title,
      videoId,
      playable: false,
      message: "Creating the 3D scene, female narration, captions, music, and vertical video.",
    };
  }
  if (job?.status === "failed" || video?.status === "failed") {
    return {
      phase: "failed" as const,
      title,
      videoId,
      playable: false,
      message: video?.error || "This Short could not be finished.",
    };
  }
  if (video && (video.status === "approved" || video.status === "published" || video.status === "publishing" || video.quality?.passed)) {
    return {
      phase: "ready" as const,
      title: video.title,
      videoId: video.id,
      playable,
      message: playable ? "Video ready." : "Video ready. The full file stayed on the laptop. This hosted copy does not keep large videos.",
    };
  }
  if (job?.status === "done") {
    return {
      phase: "failed" as const,
      title,
      videoId,
      playable: false,
      message: "The render finished, but this copy has no video to show.",
    };
  }
  return {
    phase: "queued" as const,
    title,
    videoId,
    playable: false,
    message: "Your Short is queued.",
  };
}

export function loadProduction(store: ShortsStore, id: string) {
  reopenGenerationCaps(store);
  const job = store.topic(id);
  const linked = job?.resultVideoId ? store.getVideo(job.resultVideoId) : null;
  const video = linked || store.getVideo(id);
  return describeProduction({
    job,
    video,
    workerOnline: workerLink(store.setting("worker_last_seen") || null).state === "online",
  });
}
