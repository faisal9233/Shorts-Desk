import type { VideoStatus } from "./types";

export const STATUS_LABEL: Record<VideoStatus, string> = {
  draft: "Draft",
  script_ready: "Script Ready",
  production: "Production",
  rendering: "Rendering",
  quality_check: "Quality Check",
  approved: "Approved",
  publishing: "Publishing",
  published: "Published",
  failed: "Failed",
  paused: "Paused",
};

export function statusTone(status: VideoStatus): "neutral" | "good" | "bad" | "warn" {
  if (status === "published" || status === "approved") return "good";
  if (status === "failed") return "bad";
  if (status === "paused" || status === "quality_check" || status === "publishing") return "warn";
  return "neutral";
}
