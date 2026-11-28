import type { VideoStatus } from "./types";

const ALLOWED: Record<VideoStatus, VideoStatus[]> = {
  draft: ["script_ready", "failed"],
  script_ready: ["production", "failed"],
  production: ["rendering", "failed"],
  rendering: ["quality_check", "failed"],
  quality_check: ["approved", "failed"],
  approved: ["publishing", "paused", "failed"],
  publishing: ["published", "paused", "failed"],
  published: [],
  failed: ["draft", "script_ready", "quality_check"],
  paused: ["approved", "publishing", "failed"],
};

export function canTransition(from: VideoStatus, to: VideoStatus) {
  return ALLOWED[from].includes(to);
}

export function assertTransition(from: VideoStatus, to: VideoStatus) {
  if (!canTransition(from, to)) {
    throw new Error(`Cannot move a video from ${from} to ${to}.`);
  }
}

export function allowedNext(from: VideoStatus) {
  return ALLOWED[from];
}
