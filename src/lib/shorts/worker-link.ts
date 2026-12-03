import { timingSafeEqual } from "crypto";
import { mkdirSync, writeFileSync } from "fs";
import { join, resolve, sep } from "path";
import { dailyLimitMessage } from "./channels";
import { normalizeWorkerToken } from "./env-file";
import type { ShortsStore } from "./db";
import { startOfSgtDay } from "./time";
import type { Angle, QualityReport, Scene, TopicJob, VideoRecord } from "./types";
import { ANGLES, AI_DISCLOSURE } from "./types";

const MAX_THUMB = 250_000;
const MAX_VIDEO = 4_000_000;

export function workerLink(lastSeen: string | null, now = Date.now()) {
  if (!lastSeen) return { state: "offline" as const, detail: "No laptop worker has checked in. Rendering is unavailable until it does." };
  const age = now - new Date(lastSeen).getTime();
  if (!Number.isFinite(age) || age < 0) return { state: "offline" as const, detail: "The last heartbeat could not be read." };
  if (age <= 2 * 60 * 1000) return { state: "online" as const, detail: "The laptop worker checked in within the last two minutes." };
  const minutes = Math.max(1, Math.round(age / 60000));
  return { state: "offline" as const, detail: `Last check-in was ${minutes} minutes ago. Pending jobs stay queued.` };
}

export function workerAuthorized(header: string | null, expected: string | undefined) {
  const secret = normalizeWorkerToken(expected || "");
  if (secret.length < 16) return false;
  const presented = /^Bearer\s+([\s\S]*)$/i.exec(header || "")?.[1] || "";
  const token = normalizeWorkerToken(presented, { allowAssignment: true });
  if (!token) return false;
  const a = Buffer.from(token);
  const b = Buffer.from(secret);
  if (a.length !== b.length) return false;
  return timingSafeEqual(a, b);
}

export function queueRemoteJob(
  store: ShortsStore,
  input: { channelId: string; topic: string; sourceNotes: string; angle?: Angle | null },
  now = new Date(),
) {
  const channel = store.getChannel(input.channelId);
  if (!channel) return { ok: false as const, message: "Channel not found." };
  if (channel.activation !== "pilot") {
    return { ok: false as const, message: "Only the pilot channel can queue a Short." };
  }
  const kept = store.generationUsed(channel.id, now);
  if (kept >= channel.dailyTarget) {
    return { ok: false as const, message: dailyLimitMessage({ name: channel.name, kept, published: store.publishedToday(channel.id, now), target: channel.dailyTarget }) };
  }
  const queued = store.listTopics().find((job) => job.channelId === channel.id && sameTopic(job.topic, input.topic) && (job.status === "pending" || job.status === "claimed"));
  if (queued) {
    return { ok: true as const, jobId: queued.id, message: "This topic is already queued. A second copy was not created." };
  }
  const jobId = store.addTopic(input, now);
  store.addTask({
    agent: "manager",
    task: "Queue a Short for the laptop worker",
    channelId: channel.id,
    videoId: null,
    startedAt: now.toISOString(),
    completedAt: now.toISOString(),
    tools: ["queue"],
    success: true,
    error: null,
    nextAction: "The laptop renders this when it is online. The hosted desk does not encode video.",
  });
  return {
    ok: true as const,
    jobId,
    message: "Queued for the laptop worker. This host did not render the video. It stays pending until the worker checks in.",
  };
}

export type WorkerResult = {
  jobId: string;
  ok: boolean;
  message: string;
  videoId?: string;
  title?: string;
  topic?: string;
  angle?: string;
  script?: string;
  description?: string;
  tags?: string[];
  scenes?: Scene[];
  quality?: QualityReport;
  durationSec?: number;
  width?: number;
  height?: number;
  thumbnailBase64?: string;
  videoBase64?: string;
  captionsText?: string;
};

export function acceptWorkerResult(store: ShortsStore, mediaRoot: string, result: WorkerResult, now = new Date()) {
  const job = store.topic(result.jobId);
  if (!job || (job.status !== "claimed" && job.status !== "pending")) {
    return { ok: false as const, message: "That job is not waiting for a result." };
  }
  if (!result.ok && /today's target/i.test(result.message)) {
    store.releaseTopic(job.id);
    return { ok: false as const, message: result.message };
  }
  const videoId = safeId(result.videoId || result.jobId);
  const dir = join(mediaRoot, videoId);
  mkdirSync(dir, { recursive: true });
  const thumbnailPath = writeBounded(dir, mediaRoot, "thumbnail.jpg", result.thumbnailBase64, MAX_THUMB);
  const filePath = writeBounded(dir, mediaRoot, "video.mp4", result.videoBase64, MAX_VIDEO);
  const captionsPath = result.captionsText
    ? writeBounded(dir, mediaRoot, "captions.srt", Buffer.from(result.captionsText.slice(0, 100_000), "utf8").toString("base64"), 200_000)
    : null;
  const angle = ANGLES.find((item) => item === result.angle) || job.angle || "mechanism";
  const quality = result.quality || null;
  const passed = Boolean(result.ok && quality?.passed);
  const status = passed ? "approved" : "failed";
  const record: VideoRecord = {
    id: videoId,
    channelId: job.channelId,
    title: (result.title || job.topic).slice(0, 140),
    topic: (result.topic || job.topic).slice(0, 180),
    angle,
    status,
    script: (result.script || "").slice(0, 8000),
    description: (result.description || "").slice(0, 5000),
    tags: (result.tags || []).slice(0, 12).map((tag) => tag.slice(0, 40)),
    brief: null,
    scenes: (result.scenes || []).slice(0, 8),
    contentIdentity: `worker:${videoId}`,
    quality,
    error: passed ? null : result.message.slice(0, 500),
    filePath,
    thumbnailPath,
    captionsPath,
    youtubeVideoId: null,
    youtubeUrl: null,
    durationSec: result.durationSec ?? null,
    width: result.width ?? null,
    height: result.height ?? null,
    disclosure: AI_DISCLOSURE,
    createdAt: now.toISOString(),
    uploadedAt: null,
  };
  const start = startOfSgtDay(now).getTime();
  const today = store.listVideos().filter((video) => video.channelId === job.channelId && sameTopic(video.topic, record.topic) && new Date(video.createdAt).getTime() >= start);
  const keptVideo = today.find((video) => video.status !== "failed" && video.status !== "draft");
  if (keptVideo) {
    store.attachTopicResult(job.id, keptVideo.id);
    store.finishTopic(job.id, "done");
    return { ok: true as const, videoId: keptVideo.id, message: "This topic already has a Short for this Singapore day. A second copy was not created." };
  }
  const failedVideo = today.find((video) => video.status === "failed");
  if (failedVideo) {
    record.id = failedVideo.id;
    record.createdAt = failedVideo.createdAt;
    store.rewriteFailedVideo(failedVideo.id, record, status);
  } else if (!store.getVideo(record.id)) store.insertVideo(record);
  const savedId = record.id;
  store.attachTopicResult(job.id, savedId);
  store.finishTopic(job.id, passed ? "done" : "failed");
  store.enqueue(savedId, passed ? "waiting_publish" : "blocked", passed ? "The laptop worker passed the file to the queue. Nothing was uploaded." : result.message, now);
  store.addTask({
    agent: passed ? "quality" : "editor",
    task: passed ? "Accept a laptop render" : "Record a failed laptop render",
    channelId: job.channelId,
    videoId: savedId,
    startedAt: now.toISOString(),
    completedAt: now.toISOString(),
    tools: ["ffmpeg", "espeak-ng"],
    success: passed,
    error: passed ? null : result.message.slice(0, 500),
    nextAction: passed ? "Hold the file until YouTube OAuth is connected and uploads are armed." : "Correct the note and queue it again.",
  });
  return {
    ok: true as const,
    videoId: savedId,
    message: passed ? "The Short is in the publishing queue. YouTube was not called." : "The failure is saved. YouTube was not called.",
  };
}

export function deploymentHealth() {
  const hosted = process.env.RENDER === "true" || dashboardModeFromEnv();
  return {
    host: process.env.RENDER === "true" ? "render" : "local",
    url: process.env.RENDER_EXTERNAL_URL || null,
    commit: process.env.RENDER_GIT_COMMIT || null,
    service: process.env.RENDER_SERVICE_NAME || null,
    persistence: hosted && process.env.SHORTS_RUNTIME === "dashboard" ? ("ephemeral" as const) : ("local-sqlite" as const),
    autoDeploy: "checksPass" as const,
  };
}

function dashboardModeFromEnv() {
  return process.env.SHORTS_RUNTIME === "dashboard";
}

function sameTopic(left: string, right: string) {
  return left.trim().toLowerCase() === right.trim().toLowerCase();
}

function safeId(value: string) {
  const cleaned = value.replace(/[^a-zA-Z0-9-]/g, "").slice(0, 80);
  return cleaned.length >= 8 ? cleaned : `video-${Date.now()}`;
}

function writeBounded(dir: string, root: string, name: string, payload: string | undefined, maxChars: number) {
  if (!payload) return null;
  const compact = payload.replace(/\s/g, "");
  if (compact.length > maxChars || !/^[A-Za-z0-9+/=]+$/.test(compact)) return null;
  const bytes = Buffer.from(compact, "base64");
  if (bytes.length === 0 || bytes.length > maxChars) return null;
  const file = resolve(dir, name);
  const base = resolve(root);
  if (file !== base && !file.startsWith(base + sep)) return null;
  writeFileSync(file, bytes);
  return file;
}

export type DeskJob = TopicJob;
