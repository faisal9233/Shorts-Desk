import { createHash } from "crypto";
import { dailyLimitMessage } from "./channels";
import type { ShortsStore } from "./db";
import { internalSourceNote } from "./script";
import { sgtDayKey } from "./time";
import type { Angle, TopicJob, VideoRecord } from "./types";
import { workerLink } from "./worker-link";

const CATALOG: Array<{ topic: string; angle: Angle }> = [
  { topic: "why a kettle lid rattles before the water boils", angle: "mechanism" },
  { topic: "what one kettle sound does not prove about the water", angle: "limitation" },
  { topic: "the difference between a boiling claim and the sound of the lid", angle: "misconception" },
  { topic: "how a loose window rattles when the wind changes", angle: "mechanism" },
  { topic: "what a single draft cannot prove about the whole room", angle: "limitation" },
  { topic: "why a cold glass fogs on the outside of a warm room", angle: "worked_example" },
  { topic: "how a shadow gets longer when the light moves lower", angle: "mechanism" },
  { topic: "what one shadow does not prove about the weather", angle: "limitation" },
  { topic: "the difference between a wet road and rain that is still falling", angle: "comparison" },
  { topic: "why a metal spoon feels colder than a wooden one", angle: "mechanism" },
  { topic: "what the feel of a spoon does not prove about its temperature", angle: "misconception" },
  { topic: "how a bicycle pump warms the air it compresses", angle: "worked_example" },
];

export function selectDailyTopics(dayKey: string, usedTopics: string[] = [], count = 3) {
  const wanted = Math.max(1, Math.min(count, CATALOG.length));
  const unused = CATALOG.filter((item) => !usedTopics.includes(item.topic));
  const pool = unused.length >= wanted ? unused : CATALOG;
  const start = createHash("sha256").update(dayKey).digest()[0] ?? 0;
  const picked: Array<{ topic: string; angle: Angle }> = [];
  for (let offset = 0; picked.length < wanted && offset < pool.length; offset += 1) {
    const item = pool[(start + offset) % pool.length];
    if (!item || picked.some((chosen) => chosen.topic === item.topic)) continue;
    picked.push(item);
  }
  return picked;
}

export function startDailyRun(store: ShortsStore, now = new Date()) {
  const channel = connectedPilot(store) || store.listChannels().find((item) => item.activation === "pilot");
  if (!channel) return { ok: false as const, message: "Add a pilot channel before starting a daily run." };
  const dayKey = sgtDayKey(now);
  const existing = store.dailyBatch(channel.id, dayKey);
  if (existing) {
    return { ok: true as const, created: false, batchId: existing.id, message: "Today's run is already active. No second batch was created." };
  }
  const kept = store.slotsUsed(channel.id, now);
  const published = store.publishedToday(channel.id, now);
  const room = channel.dailyTarget - kept;
  if (room <= 0) {
    return {
      ok: true as const,
      created: false,
      batchId: "",
      message: dailyLimitMessage({ name: channel.name, kept, published, target: channel.dailyTarget }),
    };
  }
  let batchId: string;
  try {
    batchId = store.insertDailyBatch({ channelId: channel.id, dayKey }, now);
  } catch (error) {
    const again = store.dailyBatch(channel.id, dayKey);
    if (again) return { ok: true as const, created: false, batchId: again.id, message: "Today's run is already active. No second batch was created." };
    throw error;
  }
  const used = store.listVideos().filter((video) => video.status !== "failed" && video.status !== "draft").map((video) => video.topic);
  const picked = selectDailyTopics(dayKey, used, room);
  for (const item of picked) {
    store.addTopic(
      { channelId: channel.id, topic: item.topic, sourceNotes: internalSourceNote(item.topic), angle: item.angle, batchId },
      now,
    );
  }
  store.addTask({
    agent: "manager",
    task: "Start the daily run",
    channelId: channel.id,
    videoId: null,
    startedAt: now.toISOString(),
    completedAt: now.toISOString(),
    tools: ["daily-batch"],
    success: true,
    error: null,
    nextAction: `The laptop worker renders ${picked.length} Shorts. The browser does not need to stay open.`,
  });
  return { ok: true as const, created: true, batchId, message: `Today's ${picked.length} Shorts are queued. You can close this page.` };
}

export type DailyItem = {
  id: string;
  topic: string;
  jobStatus: TopicJob["status"] | "missing";
  title: string | null;
  videoId: string | null;
  videoStatus: string | null;
  error: string | null;
  youtubeUrl: string | null;
};

export function describeDailyRun(store: ShortsStore, now = new Date()) {
  const channel = connectedPilot(store) || store.listChannels().find((item) => item.activation === "pilot");
  const dayKey = sgtDayKey(now);
  const batch = channel ? store.dailyBatch(channel.id, dayKey) : null;
  const jobs = batch ? store.topicsInBatch(batch.id) : [];
  const items = jobs.map((job) => itemOf(job, job.resultVideoId ? store.getVideo(job.resultVideoId) : null));
  const done = items.filter((item) => item.jobStatus === "done" || item.jobStatus === "failed").length;
  const failed = items.filter((item) => item.jobStatus === "failed" || item.videoStatus === "failed").length;
  const uploaded = items.filter((item) => item.videoStatus === "published").length;
  const creating = items.some((item) => item.jobStatus === "claimed" || item.jobStatus === "pending");
  const workerOnline = workerLink(store.setting("worker_last_seen") || null).state === "online";
  const youtubeConnected = Boolean(channel && store.hasToken(channel.id));
  const autoPublish = store.uploadArmed();
  const dailyTarget = channel?.dailyTarget ?? 3;
  const publishedToday = channel ? store.publishedToday(channel.id, now) : 0;
  const keptToday = channel ? store.slotsUsed(channel.id, now) : 0;
  const targetReached = Boolean(channel && (keptToday >= dailyTarget || publishedToday >= dailyTarget));
  const status: "idle" | "queued" | "creating" | "finished" = !batch ? "idle" : creating ? (items.some((item) => item.jobStatus === "claimed") ? "creating" : "queued") : "finished";
  const targetNote = !channel
    ? ""
    : targetReached
      ? dailyLimitMessage({ name: channel.name, kept: keptToday, published: publishedToday, target: dailyTarget })
      : `${publishedToday} of ${dailyTarget} Shorts published today. The count resets at midnight Singapore time.`;
  return {
    dayKey,
    batchId: batch?.id || null,
    channelId: channel?.id || null,
    channelName: channel?.name || null,
    dailyTarget,
    publishedToday,
    keptToday,
    targetReached,
    targetNote,
    status,
    total: items.length,
    done,
    failed,
    uploaded,
    workerOnline,
    youtubeConnected,
    autoPublish,
    items,
    message: runMessage({ status, workerOnline, youtubeConnected, autoPublish, done, total: items.length }),
  };
}

function itemOf(job: TopicJob, video: VideoRecord | null): DailyItem {
  return {
    id: job.id,
    topic: job.topic,
    jobStatus: job.status,
    title: video?.title || null,
    videoId: video?.id || null,
    videoStatus: video?.status || null,
    error: video?.error || null,
    youtubeUrl: video?.youtubeUrl || null,
  };
}

function connectedPilot(store: ShortsStore) {
  return store.listChannels().find((channel) => channel.activation === "pilot" && store.hasToken(channel.id));
}

function runMessage(input: { status: string; workerOnline: boolean; youtubeConnected: boolean; autoPublish: boolean; done: number; total: number }) {
  if (input.status === "idle") return "Starts when you click. There is no fixed time.";
  if (!input.workerOnline && input.status !== "finished") return "The run is queued. It continues when the laptop worker is online. This page can stay closed.";
  if (input.status === "finished") {
    return input.autoPublish && input.youtubeConnected
      ? `The daily run finished ${input.done} of ${input.total}. Passed Shorts can upload while auto-publishing is on.`
      : `The daily run finished ${input.done} of ${input.total}. Nothing is uploaded until YouTube is connected and auto-publishing is on.`;
  }
  return "The laptop worker is making today's Shorts. You can close this page.";
}
