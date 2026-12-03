export const VIDEO_STATUSES = [
  "draft",
  "script_ready",
  "production",
  "rendering",
  "quality_check",
  "approved",
  "publishing",
  "published",
  "failed",
  "paused",
] as const;

export type VideoStatus = (typeof VIDEO_STATUSES)[number];

export const ANGLES = [
  "mechanism",
  "misconception",
  "worked_example",
  "limitation",
  "comparison",
] as const;

export type Angle = (typeof ANGLES)[number];

export const AGENTS = [
  "manager",
  "research",
  "script",
  "media",
  "voice",
  "editor",
  "quality",
  "publishing",
  "analytics",
  "reporting",
] as const;

export type AgentName = (typeof AGENTS)[number];

export type ConnectionStatus = "not_connected" | "needs_setup" | "connected" | "quota_paused";
export type Activation = "pilot" | "standby" | "disabled";

export type Channel = {
  id: string;
  name: string;
  youtubeChannelId: string | null;
  niche: string;
  connectionStatus: ConnectionStatus;
  dailyTarget: number;
  activation: Activation;
  agentStatus: "idle" | "working" | "blocked";
  subscriberCount: number | null;
  totalViews: number | null;
  viewsSource: "none" | "youtube_api";
  revenueMicros: number | null;
  revenueSource: "none" | "youtube_api";
  createdAt: string;
};

export type Scene = {
  kicker: string;
  heading: string;
  body: string;
  narration: string;
  visual?: string;
  stage?: number;
};

export type TopicBrief = {
  topic: string;
  niche: string;
  angle: Angle;
  sourceNote: string;
  claimBoundary: string;
};

export type QualityCheck = {
  id: string;
  label: string;
  passed: boolean;
  detail: string;
};

export type QualityReport = {
  passed: boolean;
  checks: QualityCheck[];
  blockedPublish: boolean;
  summary: string;
};

export type VideoRecord = {
  id: string;
  channelId: string;
  title: string;
  topic: string;
  angle: Angle;
  status: VideoStatus;
  script: string;
  description: string;
  tags: string[];
  brief: TopicBrief | null;
  scenes: Scene[];
  contentIdentity: string;
  quality: QualityReport | null;
  error: string | null;
  filePath: string | null;
  thumbnailPath: string | null;
  captionsPath: string | null;
  youtubeVideoId: string | null;
  youtubeUrl: string | null;
  durationSec: number | null;
  width: number | null;
  height: number | null;
  disclosure: string;
  createdAt: string;
  uploadedAt: string | null;
};

export type AgentTask = {
  id: string;
  agent: AgentName;
  task: string;
  channelId: string | null;
  videoId: string | null;
  startedAt: string;
  completedAt: string | null;
  tools: string[];
  success: boolean;
  error: string | null;
  nextAction: string;
};

export type QueueItem = {
  id: string;
  videoId: string;
  state: "waiting_quality" | "waiting_publish" | "blocked" | "done";
  reason: string;
  createdAt: string;
  updatedAt: string;
};

export type TopicJob = {
  id: string;
  channelId: string;
  topic: string;
  sourceNotes: string;
  angle: Angle | null;
  status: "pending" | "claimed" | "done" | "failed";
  createdAt: string;
  claimedAt: string | null;
  resultVideoId: string | null;
  batchId: string | null;
};

export type MediaProbe = {
  exists: boolean;
  playable: boolean;
  width: number;
  height: number;
  durationSec: number;
  hasAudio: boolean;
  meanVolumeDb: number | null;
  maxVolumeDb: number | null;
  captionCueCount: number;
  captionEndSec: number;
};

export type VisualAsset = {
  kind: "generated";
  license: "original-generated";
  commercialUse: true;
  source: string;
};

export const AI_DISCLOSURE =
  "This short uses AI-assisted writing, a synthetic voice, and visuals generated on this computer. It is an explanation, not professional, medical, or financial advice.";

export const MAX_CHANNELS = 10;
export const PILOT_DAILY_TARGET = 3;
export const MAX_DAILY_TARGET = 30;
export const UPLOAD_QUOTA_COST = 1600;
export const DEFAULT_DAILY_QUOTA = 10000;
