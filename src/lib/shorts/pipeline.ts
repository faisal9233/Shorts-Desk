import { mkdirSync, writeFileSync } from "fs";
import { join } from "path";
import { randomUUID } from "crypto";
import { dailyLimitMessage } from "./channels";
import type { ShortsStore } from "./db";
import { publishingDecision, quotaFailure } from "./publish";
import { runQualityChecks, type NarrationVoice } from "./quality";
import { composeScript, isAutomaticNote, repetitiveAgainst } from "./script";
import type { AgentName, Angle, MediaProbe, Scene, VideoRecord, VisualAsset } from "./types";
import { AI_DISCLOSURE, DEFAULT_DAILY_QUOTA } from "./types";
import { sgtDayKey, startOfSgtDay } from "./time";

export type RenderResult =
  | {
      ok: true;
      videoPath: string;
      thumbnailPath: string;
      captionsPath: string;
      probe: MediaProbe;
      tools: string[];
      assets: VisualAsset[];
      voice: NarrationVoice;
    }
  | { ok: false; error: string; tools: string[] };

export type MediaEngine = {
  render: (spec: { title: string; disclosure: string; scenes: Scene[] }, outDir: string) => Promise<RenderResult>;
};

export type UploadResult =
  | { ok: true; videoId: string; url: string }
  | { ok: false; error: string; quota: boolean };

const ORIGINAL_ASSET: VisualAsset = {
  kind: "generated",
  license: "original-generated",
  commercialUse: true,
  source: "FFmpeg frames drawn on this computer. No stock clips and no music bed.",
};

export async function produceShort(
  store: ShortsStore,
  input: { channelId: string; topic: string; sourceNotes: string; angle?: Angle | null; outDir: string; deskQueued?: boolean },
  engine: MediaEngine,
  now = new Date(),
) {
  const channel = store.getChannel(input.channelId);
  if (!channel) return { ok: false as const, message: "Channel not found." };
  if (channel.activation !== "pilot") {
    return { ok: false as const, message: "Only the pilot channel can produce Shorts. Standby channels stay off until you replace the pilot." };
  }
  const kept = store.slotsUsed(channel.id, now);
  if (!input.deskQueued && kept >= channel.dailyTarget) {
    return {
      ok: false as const,
      message: dailyLimitMessage({ name: channel.name, kept, published: store.publishedToday(channel.id, now), target: channel.dailyTarget }),
    };
  }
  const today = store.listVideos().filter((video) => video.channelId === channel.id && sameTopic(video.topic, input.topic) && new Date(video.createdAt).getTime() >= startOfSgtDay(now).getTime());
  const existing = today.find((video) => video.status !== "failed" && video.status !== "draft");
  if (existing) {
    return { ok: true as const, videoId: existing.id, message: "This topic already has a Short for this Singapore day. A second copy was not created." };
  }
  const reuseId = today.find((video) => video.status === "failed")?.id;

  store.setAgentStatus(channel.id, "working");
  const started = now.toISOString();
  const composed = composeScript({
    topic: input.topic,
    niche: channel.niche,
    sourceNotes: input.sourceNotes,
    angle: input.angle,
  });

  if (!composed.ok) {
    const hide = composed.reason.includes("minors");
    const video = blankVideo(store, {
      channelId: channel.id,
      title: "Blocked before production",
      topic: hide ? "[blocked topic]" : input.topic.slice(0, 180),
      angle: input.angle || "mechanism",
      script: "",
      description: "",
      now,
      reuseId,
    });
    store.transition(video.id, "failed", { error: composed.reason });
    task(store, "research", "Prepare topic brief", channel.id, video.id, started, false, composed.reason, "Rewrite the topic and note.");
    task(store, "manager", "Stop the run", channel.id, video.id, started, false, composed.reason, "No render was started.");
    store.enqueue(video.id, "blocked", composed.reason, now);
    store.setAgentStatus(channel.id, "blocked");
    writeReport(input.outDir, video.id, { passed: false, reason: composed.reason });
    return { ok: false as const, videoId: video.id, message: composed.reason };
  }

  const library = store.listVideos().filter((video) => video.status !== "failed");
  if (library.some((video) => video.contentIdentity === composed.contentIdentity)) {
    return failEarly(store, channel.id, input, composed, now, "This exact script already exists. Change the topic or the angle.", reuseId);
  }
  const automatic = isAutomaticNote(input.topic, input.sourceNotes);
  const similar = repetitiveAgainst(
    automatic ? input.topic : input.sourceNotes,
    library.map((video) => (automatic ? video.topic : video.brief?.sourceNote || video.script)),
  );
  if (similar.repetitive) {
    return failEarly(
      store,
      channel.id,
      input,
      composed,
      now,
      `The wording is too close to an existing Short (overlap ${similar.score.toFixed(2)}).`,
      reuseId,
    );
  }

  const video = blankVideo(store, {
    channelId: channel.id,
    title: composed.title,
    topic: composed.brief.topic,
    angle: composed.angle,
    script: composed.narration,
    description: composed.description,
    now,
    tags: composed.tags,
    brief: composed.brief,
    scenes: composed.scenes,
    identity: composed.contentIdentity,
    reuseId,
  });
  task(store, "manager", "Assign production", channel.id, video.id, started, true, null, "Research, script, picture, voice, edit, then check.");
  task(store, "research", "Prepare topic brief", channel.id, video.id, started, true, null, "Write the script from the brief.", ["local-brief"]);
  store.transition(video.id, "script_ready");
  task(store, "script", "Write script", channel.id, video.id, started, true, null, "Plan original frames.", ["local-script"]);
  store.transition(video.id, "production");
  task(store, "media", "Assign original visuals", channel.id, video.id, started, true, null, "Synthesize narration and assemble.", [ORIGINAL_ASSET.source]);

  const dir = join(input.outDir, video.id);
  mkdirSync(dir, { recursive: true });
  store.transition(video.id, "rendering");
  let rendered = await engine.render({ title: composed.title, disclosure: composed.disclosure, scenes: composed.scenes }, dir);
  if (!rendered.ok) {
    rendered = await engine.render({ title: composed.title, disclosure: composed.disclosure, scenes: composed.scenes }, dir);
  }
  if (!rendered.ok) {
    store.transition(video.id, "failed", { error: rendered.error });
    task(store, "voice", "Synthesize narration", channel.id, video.id, started, false, rendered.error, "Install espeak-ng and FFmpeg, then recheck.", rendered.tools);
    task(store, "editor", "Assemble vertical Short", channel.id, video.id, started, false, rendered.error, "Retry rendering after the tool error is fixed.", rendered.tools);
    store.enqueue(video.id, "blocked", rendered.error, now);
    store.setAgentStatus(channel.id, "blocked");
    writeReport(dir, video.id, { passed: false, reason: rendered.error });
    return { ok: false as const, videoId: video.id, message: rendered.error };
  }

  task(store, "voice", "Synthesize narration", channel.id, video.id, started, true, null, "Assemble the vertical file.", rendered.tools);
  task(store, "editor", "Assemble vertical Short", channel.id, video.id, started, true, null, "Run quality checks.", rendered.tools);
  store.transition(video.id, "quality_check", {
    filePath: rendered.videoPath,
    thumbnailPath: rendered.thumbnailPath,
    captionsPath: rendered.captionsPath,
    durationSec: rendered.probe.durationSec,
    width: rendered.probe.width,
    height: rendered.probe.height,
  });

  const quality = runQualityChecks({
    probe: rendered.probe,
    narration: composed.narration,
    title: composed.title,
    description: composed.description,
    disclosure: composed.disclosure,
    assets: rendered.assets,
    duplicate: false,
    repetitive: false,
    scriptAccepted: true,
    hasMusic: false,
    voice: rendered.voice,
  });
  writeReport(dir, video.id, quality);
  if (!quality.passed) {
    store.transition(video.id, "failed", { quality, error: quality.summary });
    task(store, "quality", "Run policy and file checks", channel.id, video.id, started, false, quality.summary, "Correct the failed checks and run them again.", ["local-quality"]);
    store.enqueue(video.id, "blocked", quality.summary, now);
    store.setAgentStatus(channel.id, "blocked");
    return { ok: false as const, videoId: video.id, message: quality.summary };
  }

  store.transition(video.id, "approved", { quality, error: null });
  task(store, "quality", "Run policy and file checks", channel.id, video.id, started, true, null, "Hold in the publishing queue. Do not upload yet.", ["local-quality"]);
  const gate = gateFor(store, video.id, now);
  const reason = gate.allow ? "Checks passed. The publishing agent may run when you arm uploads." : gate.reason;
  store.enqueue(video.id, "waiting_publish", reason, now);
  task(store, "publishing", "Hold for publishing", channel.id, video.id, started, true, null, reason, ["queue"]);
  task(store, "analytics", "Read stored analytics", channel.id, video.id, started, true, null, "Views and revenue stay empty until YouTube Analytics is connected.", ["none"]);
  task(store, "reporting", "Write the run report", channel.id, video.id, started, true, null, "Review the Short before any upload.", ["sqlite"]);
  store.setAgentStatus(channel.id, "idle");
  return { ok: true as const, videoId: video.id, message: "Short rendered and held in the publishing queue. Nothing was uploaded." };
}

export async function advancePublishing(
  store: ShortsStore,
  videoId: string,
  upload: (video: VideoRecord, accessToken: string) => Promise<UploadResult>,
  now = new Date(),
) {
  const video = store.getVideo(videoId);
  if (!video) return { ok: false as const, message: "Video not found." };
  const channel = store.getChannel(video.channelId);
  if (!channel) return { ok: false as const, message: "Channel not found." };
  const decision = gateFor(store, videoId, now);
  const started = now.toISOString();
  if (!decision.allow) {
    if (video.status === "approved") store.transition(videoId, "paused", { error: decision.reason });
    else store.saveFields(videoId, { error: decision.reason });
    store.enqueue(videoId, decision.reason.includes("Quality") ? "blocked" : "waiting_publish", decision.reason, now);
    task(store, "publishing", "Gate the queue", channel.id, videoId, started, false, decision.reason, "Fix the gate, then run it again.", ["queue"]);
    if (decision.reason.includes("quota")) store.setConnection(channel.id, "quota_paused");
    return { ok: false as const, message: decision.reason };
  }
  if (video.status === "approved") store.transition(videoId, "publishing");
  else if (video.status === "paused") store.transition(videoId, "publishing");
  else return { ok: false as const, message: `Publishing cannot start from ${video.status}.` };

  const token = store.readToken(channel.id);
  const current = store.getVideo(videoId)!;
  const result = await upload(current, token?.accessToken || "");
  if (!result.ok) {
    const quota = result.quota || quotaFailure(result.error);
    if (quota) {
      store.addQuota(sgtDayKey(now), DEFAULT_DAILY_QUOTA);
      store.setConnection(channel.id, "quota_paused");
    }
    store.transition(videoId, quota ? "paused" : "failed", { error: result.error });
    store.enqueue(videoId, quota ? "waiting_publish" : "blocked", result.error, now);
    task(store, "publishing", "Upload to YouTube", channel.id, videoId, started, false, result.error, quota ? "Wait for the quota to reset." : "Correct the video and recheck.", ["youtube-data-api"]);
    return { ok: false as const, message: result.error };
  }
  store.addQuota(sgtDayKey(now), decision.quotaCost);
  store.transition(videoId, "published", {
    youtubeVideoId: result.videoId,
    youtubeUrl: result.url,
    uploadedAt: now.toISOString(),
    error: null,
  });
  store.enqueue(videoId, "done", "YouTube returned a video id.", now);
  task(store, "publishing", "Upload to YouTube", channel.id, videoId, started, true, null, "Record analytics only from a later official sync.", ["youtube-data-api"]);
  return { ok: true as const, message: `Uploaded as ${result.videoId}.`, url: result.url };
}

export function gateFor(store: ShortsStore, videoId: string, now = new Date()) {
  const video = store.getVideo(videoId);
  const channel = video ? store.getChannel(video.channelId) : null;
  if (!video || !channel) return publishingDecision({
    qualityPassed: false,
    oauthConnected: false,
    uploadArmed: false,
    quotaUsed: 0,
    publishedToday: 0,
    dailyTarget: 0,
    channelActive: false,
    fileReady: false,
  });
  const publishedToday = store.publishedToday(channel.id, now);
  return publishingDecision({
    qualityPassed: Boolean(video.quality?.passed),
    oauthConnected: store.hasToken(channel.id),
    uploadArmed: store.uploadArmed(),
    quotaUsed: store.quotaUsed(sgtDayKey(now)),
    publishedToday,
    dailyTarget: channel.dailyTarget,
    channelActive: channel.activation === "pilot",
    fileReady: Boolean(video.filePath && video.durationSec),
  });
}

function failEarly(
  store: ShortsStore,
  channelId: string,
  input: { topic: string; outDir: string },
  composed: { title: string; angle: Angle; narration: string; description: string; tags: string[]; brief: VideoRecord["brief"]; scenes: Scene[]; contentIdentity: string },
  now: Date,
  reason: string,
  reuseId?: string,
) {
  const video = blankVideo(store, {
    channelId,
    title: composed.title,
    topic: input.topic,
    angle: composed.angle,
    script: composed.narration,
    description: composed.description,
    now,
    tags: composed.tags,
    brief: composed.brief,
    scenes: composed.scenes,
    identity: composed.contentIdentity,
    reuseId,
  });
  store.transition(video.id, "failed", { error: reason });
  task(store, "script", "Reject repetitive script", channelId, video.id, now.toISOString(), false, reason, "Use a different note or angle.");
  store.enqueue(video.id, "blocked", reason, now);
  store.setAgentStatus(channelId, "blocked");
  writeReport(input.outDir, video.id, { passed: false, reason });
  return { ok: false as const, videoId: video.id, message: reason };
}

function blankVideo(
  store: ShortsStore,
  input: {
    channelId: string;
    title: string;
    topic: string;
    angle: Angle;
    script: string;
    description: string;
    now: Date;
    tags?: string[];
    brief?: VideoRecord["brief"];
    scenes?: Scene[];
    identity?: string;
    reuseId?: string;
  },
) {
  const video: VideoRecord = {
    id: input.reuseId || randomUUID(),
    channelId: input.channelId,
    title: input.title,
    topic: input.topic,
    angle: input.angle,
    status: "draft",
    script: input.script,
    description: input.description,
    tags: input.tags || [],
    brief: input.brief || null,
    scenes: input.scenes || [],
    contentIdentity: input.identity || randomUUID(),
    quality: null,
    error: null,
    filePath: null,
    thumbnailPath: null,
    captionsPath: null,
    youtubeVideoId: null,
    youtubeUrl: null,
    durationSec: null,
    width: null,
    height: null,
    disclosure: AI_DISCLOSURE,
    createdAt: input.now.toISOString(),
    uploadedAt: null,
  };
  if (input.reuseId) {
    const reused = store.rewriteFailedVideo(input.reuseId, video, "draft");
    if (reused) return reused;
    video.id = randomUUID();
  }
  store.insertVideo(video);
  return video;
}

function sameTopic(left: string, right: string) {
  return left.trim().toLowerCase() === right.trim().toLowerCase();
}

function task(
  store: ShortsStore,
  agent: AgentName,
  name: string,
  channelId: string,
  videoId: string,
  started: string,
  success: boolean,
  error: string | null,
  nextAction: string,
  tools: string[] = [],
) {
  store.addTask({
    agent,
    task: name,
    channelId,
    videoId,
    startedAt: started,
    completedAt: new Date().toISOString(),
    tools,
    success,
    error,
    nextAction,
  });
}

function writeReport(dir: string, videoId: string, report: unknown) {
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, `${videoId}.report.json`), JSON.stringify(report, null, 2));
}
