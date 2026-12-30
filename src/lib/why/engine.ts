import { randomUUID } from "crypto";
import { join } from "path";
import type { StepStatus } from "@/lib/studio/agents";
import { openStudioDb, type StudioDb } from "@/lib/studio/db";
import { dayKey, type LaptopRun } from "@/lib/studio/engine";
import type { VideoMeta } from "@/lib/studio/content";
import { nextWrittenEpisode, WHY_TOPICS, whyEpisodeFor, whyTopicByNo, writtenScripts, type WhyEpisode, type WhyTopic } from "./catalog";
import { whyMeta, withPhotoCredits } from "./meta";

/**
 * Dunya Ki Sair's daily work. It mirrors the kids studio (one video a day, made on the laptop, uploaded to
 * YouTube and Facebook) but keeps its own database, its own topics and one extra rule: a finished video
 * waits for the owner's OK until the owner turns on automatic publishing.
 */

export type WhyAgentId = "head" | "topic" | "script" | "seo" | "voice" | "animation" | "quality" | "review" | "youtube" | "facebook" | "marketing";
export type WhyAgent = { id: WhyAgentId; name: string; role: string; minutes: number };

export const WHY_AGENTS: readonly WhyAgent[] = [
  { id: "head", name: "Head Agent", role: "Gives each agent its task and writes the daily report.", minutes: 1 },
  { id: "topic", name: "Topic Agent", role: "Picks the next topic in order from the topic list.", minutes: 1 },
  { id: "script", name: "Script Agent", role: "Takes the written Urdu script with its sources (8+ minutes).", minutes: 1 },
  { id: "seo", name: "Title & Tags Agent", role: "Writes the title, description with sources, tags and hashtags.", minutes: 1 },
  { id: "voice", name: "Voice Agent", role: "Records the Urdu narration with the Alpha voice (Kokoro).", minutes: 20 },
  { id: "animation", name: "Animation Agent", role: "Draws the diagrams and Urdu captions and renders 1920x1080.", minutes: 45 },
  { id: "quality", name: "Quality Agent", role: "Checks length (8+ minutes), sound level and picture; cuts the Short.", minutes: 3 },
  { id: "review", name: "Owner Review", role: "Waits for your OK before the upload, until auto-publish is on.", minutes: 1 },
  { id: "youtube", name: "YouTube Agent", role: "Uploads to the Dunya Ki Sair channel (not made for kids).", minutes: 5 },
  { id: "facebook", name: "Facebook Agent", role: "Posts the video on the Dunya Ki Sair page.", minutes: 5 },
  { id: "marketing", name: "Marketing Agent", role: "Adds the playlist, the Short and the real chapters.", minutes: 5 },
];
const BY_ID = new Map(WHY_AGENTS.map((agent) => [agent.id, agent]));
const TOTAL = WHY_AGENTS.reduce((sum, agent) => sum + agent.minutes, 0);

export type WhyEnv = { youtubeConnected: boolean; facebookConnected: boolean; workerOnline: boolean };
export type WhyRunStatus = "working" | "made" | "published" | "failed";
export type WhyOutput = {
  meta?: VideoMeta;
  video?: { file?: string; seconds?: number };
  approved?: boolean;
  youtubeUrl?: string;
  facebookUrl?: string;
  shortUrl?: string;
  playlistUrl?: string;
};
export type WhyRun = { id: string; dayKey: string; topicNo: number; status: WhyRunStatus; startedAt: string; finishedAt: string | null; output: WhyOutput; report: string };
export type WhyStep = { agent: WhyAgentId; status: StepStatus; message: string };

export function whyDbPath(root = process.cwd()) {
  return process.env.SHORTS_WHY_DB || join(root, "data", "why-studio.sqlite");
}

/** The topic list's numbering. 2: Pakpattan became #1, so every earlier topic moved one place down. */
const TOPIC_ORDER = "2";

export function openWhyDb(file = whyDbPath()) {
  const db = openStudioDb(file);
  db.exec("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);");
  renumberTopics(db);
  return db;
}

/** Keeps saved runs on the same city when the topic list is renumbered (order 1 → 2: every number + 1). */
function renumberTopics(db: StudioDb) {
  const row = db.prepare("SELECT value FROM settings WHERE key = 'topic_order'").get() as { value: string } | undefined;
  if (row?.value === TOPIC_ORDER) return;
  const saved = (db.prepare("SELECT COUNT(*) AS n FROM runs").get() as { n: number }).n + (db.prepare("SELECT COUNT(*) AS n FROM topic_progress").get() as { n: number }).n;
  db.exec("BEGIN");
  try {
    if (saved > 0 && !row) {
      db.exec("UPDATE runs SET topic_no = topic_no + 1");
      db.exec("UPDATE topic_progress SET topic_no = -(topic_no + 1)");
      db.exec("UPDATE topic_progress SET topic_no = -topic_no");
    }
    db.prepare("INSERT INTO settings (key, value) VALUES ('topic_order', ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value").run(TOPIC_ORDER);
    db.exec("COMMIT");
  } catch (error) {
    db.exec("ROLLBACK");
    throw error;
  }
}

export function withWhy<T>(work: (db: StudioDb) => T): T {
  const db = openWhyDb();
  try {
    return work(db);
  } finally {
    db.close();
  }
}

type RunRow = { id: string; day_key: string; topic_no: number; status: string; started_at: string; finished_at: string | null; output_json: string; report: string };

function toRun(row: RunRow): WhyRun {
  return {
    id: row.id,
    dayKey: row.day_key,
    topicNo: row.topic_no,
    status: row.status as WhyRunStatus,
    startedAt: row.started_at,
    finishedAt: row.finished_at,
    output: JSON.parse(row.output_json || "{}") as WhyOutput,
    report: row.report,
  };
}

export function getWhyRun(db: StudioDb, id: string) {
  const row = db.prepare("SELECT * FROM runs WHERE id = ?").get(id) as RunRow | undefined;
  return row ? toRun(row) : null;
}

export function whyRunForDay(db: StudioDb, key: string) {
  const row = db.prepare("SELECT * FROM runs WHERE day_key = ?").get(key) as RunRow | undefined;
  return row ? toRun(row) : null;
}

export function listWhyRuns(db: StudioDb, limit = 30) {
  return (db.prepare("SELECT * FROM runs ORDER BY started_at DESC LIMIT ?").all(limit) as RunRow[]).map(toRun);
}

export function whyStepsOf(db: StudioDb, runId: string): WhyStep[] {
  const rows = db.prepare("SELECT agent, status, message FROM steps WHERE run_id = ?").all(runId) as Array<{ agent: string; status: string; message: string }>;
  const byId = new Map(rows.map((row) => [row.agent, row]));
  return WHY_AGENTS.map((agent) => ({ agent: agent.id, status: (byId.get(agent.id)?.status as StepStatus) || "waiting", message: byId.get(agent.id)?.message || "" }));
}

function setStep(db: StudioDb, runId: string, agent: WhyAgentId, status: StepStatus, message: string, now: Date) {
  const at = now.toISOString();
  const current = db.prepare("SELECT started_at FROM steps WHERE run_id = ? AND agent = ?").get(runId, agent) as { started_at: string | null } | undefined;
  const started = current?.started_at || (status === "waiting" ? null : at);
  const finished = status === "done" || status === "failed" ? at : null;
  db.prepare(
    "INSERT INTO steps (run_id, agent, status, message, started_at, finished_at) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(run_id, agent) DO UPDATE SET status = excluded.status, message = excluded.message, started_at = excluded.started_at, finished_at = excluded.finished_at",
  ).run(runId, agent, status, message, started, finished);
}

function saveOutput(db: StudioDb, runId: string, patch: Partial<WhyOutput>) {
  const run = getWhyRun(db, runId);
  if (run) db.prepare("UPDATE runs SET output_json = ? WHERE id = ?").run(JSON.stringify({ ...run.output, ...patch }), runId);
}

// ---------------- settings: automatic publishing ----------------

function setting(db: StudioDb, key: string) {
  return (db.prepare("SELECT value FROM settings WHERE key = ?").get(key) as { value: string } | undefined)?.value || null;
}

function saveSetting(db: StudioDb, key: string, value: string) {
  db.prepare("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value").run(key, value);
}

export function autoPublish(db: StudioDb) {
  return setting(db, "auto_publish") === "on";
}

export function approvedCount(db: StudioDb) {
  return Number(setting(db, "approved_count") || "0");
}

/** Automatic publishing can only be turned on after the owner approved at least one finished video. */
export function setAutoPublish(db: StudioDb, on: boolean) {
  if (on && approvedCount(db) < 1) return { ok: false as const, message: "Approve the first finished video first. Then automatic publishing can be turned on." };
  saveSetting(db, "auto_publish", on ? "on" : "off");
  return { ok: true as const, message: on ? "Automatic publishing is on: each finished video uploads by itself." : "Automatic publishing is off: each video waits for your OK." };
}

/** The owner watched the finished video and gives the OK to upload it. */
export function approveRun(db: StudioDb, runId: string, now = new Date()) {
  const run = getWhyRun(db, runId);
  if (!run) return { ok: false as const, message: "That video is not on the desk." };
  if (run.status !== "made") return { ok: false as const, message: run.status === "published" ? "This video is already published." : "The video is not finished yet." };
  if (run.output.approved) return { ok: true as const, message: "Already approved. It uploads at the laptop's next check." };
  saveOutput(db, runId, { approved: true });
  saveSetting(db, "approved_count", String(approvedCount(db) + 1));
  setStep(db, runId, "review", "done", "Approved by you.", now);
  for (const agent of ["youtube", "facebook"] as const) {
    const step = whyStepsOf(db, runId).find((item) => item.agent === agent);
    if (step?.status !== "done") setStep(db, runId, agent, "waiting", "Approved. Uploads at the laptop's next check (within 10 minutes).", now);
  }
  writeWhyReport(db, runId);
  return { ok: true as const, message: "Approved. The laptop uploads it within about 10 minutes." };
}

export function mayPublish(db: StudioDb, run: WhyRun) {
  return Boolean(run.output.approved) || autoPublish(db);
}

// ---------------- topics ----------------

function topicState(db: StudioDb) {
  const rows = db.prepare("SELECT topic_no, status FROM topic_progress").all() as Array<{ topic_no: number; status: string }>;
  return new Map(rows.map((row) => [row.topic_no, row.status]));
}

export function nextWhyTopic(db: StudioDb): WhyTopic | null {
  const taken = topicState(db);
  return WHY_TOPICS.find((topic) => taken.get(topic.no) !== "done" && taken.get(topic.no) !== "in_progress") || null;
}

function setTopic(db: StudioDb, no: number, status: "in_progress" | "done", runId: string, now: Date, urls: { youtube?: string; facebook?: string } = {}) {
  db.prepare(
    "INSERT INTO topic_progress (topic_no, status, run_id, completed_at, youtube_url, facebook_url) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(topic_no) DO UPDATE SET status = excluded.status, run_id = excluded.run_id, completed_at = excluded.completed_at, youtube_url = COALESCE(excluded.youtube_url, topic_progress.youtube_url), facebook_url = COALESCE(excluded.facebook_url, topic_progress.facebook_url)",
  ).run(no, status, runId, status === "done" ? now.toISOString() : null, urls.youtube || null, urls.facebook || null);
}

// ---------------- the daily run ----------------

export function startWhyToday(db: StudioDb, env: WhyEnv, now = new Date()): { run: WhyRun | null; duplicate: boolean; message: string } {
  const key = dayKey(now);
  const existing = whyRunForDay(db, key);
  if (existing) return { run: existing, duplicate: true, message: "Dunya Ki Sair: today's video is already in progress." };
  const topic = nextWhyTopic(db);
  if (!topic) return { run: null, duplicate: false, message: "Dunya Ki Sair: every topic is finished. Add more topics." };
  const episode = whyEpisodeFor(topic.no);
  if (!episode) {
    return { run: null, duplicate: false, message: `Dunya Ki Sair: topic #${topic.no} (${topic.title}) has no written script yet, so no video was started. Ask for the next scripts.` };
  }
  const id = randomUUID();
  db.prepare("INSERT INTO runs (id, day_key, topic_no, status, started_at) VALUES (?, ?, ?, 'working', ?)").run(id, key, topic.no, now.toISOString());
  for (const agent of WHY_AGENTS) setStep(db, id, agent.id, "waiting", "", now);
  setTopic(db, topic.no, "in_progress", id, now);
  setStep(db, id, "head", "active", "Started today's work and gave each agent its task.", now);
  setStep(db, id, "topic", "done", `Picked topic #${topic.no}: ${topic.title} (${topic.category}).`, now);
  setStep(db, id, "script", "done", `Took the written Urdu script: ${episode.words} words (about ${episode.minutes} minutes), ${episode.chapters.length} chapters, ${episode.sources.length} sources.`, now);
  const meta = whyMeta(topic, episode);
  setStep(db, id, "seo", "done", `Title, description with sources, ${meta.tags.length} tags and ${meta.hashtags.length} hashtags are ready.`, now);
  saveOutput(db, id, { meta });
  setStep(db, id, "voice", "waiting", env.workerOnline ? "Queued for the laptop." : "Waiting for the laptop to come online.", now);
  setStep(db, id, "review", "waiting", autoPublish(db) ? "Automatic publishing is on." : "After the quality check, the video waits for your OK.", now);
  writeWhyReport(db, id);
  return { run: getWhyRun(db, id), duplicate: false, message: `Dunya Ki Sair: started #${topic.no} ${topic.title}.` };
}

export type WhyJob = { runId: string; day: string; topic: WhyTopic; episode: WhyEpisode; meta?: VideoMeta; next?: { ur: string; hi: string } };

function jobFor(run: WhyRun): WhyJob | null {
  const topic = whyTopicByNo(run.topicNo);
  const episode = whyEpisodeFor(run.topicNo);
  const next = nextWrittenEpisode(run.topicNo)?.name;
  return topic && episode ? { runId: run.id, day: run.dayKey, topic, episode, meta: run.output.meta, ...(next ? { next } : {}) } : null;
}

export function claimWhyJob(db: StudioDb, now = new Date()) {
  const row = db
    .prepare("SELECT r.* FROM runs r JOIN steps s ON s.run_id = r.id AND s.agent = 'voice' WHERE r.status = 'working' AND s.status = 'waiting' ORDER BY r.started_at LIMIT 1")
    .get() as RunRow | undefined;
  if (!row) return null;
  const job = jobFor(toRun(row));
  if (!job) return null;
  setStep(db, row.id, "voice", "active", "The laptop is recording the Urdu narration.", now);
  writeWhyReport(db, row.id);
  return job;
}

/** After a desk restart (Render's disk is wiped), the laptop gives back the runs it keeps. */
export function restoreWhyRun(db: StudioDb, laptop: LaptopRun, now = new Date()) {
  if (getWhyRun(db, laptop.runId) || whyRunForDay(db, laptop.day)) return false;
  // The laptop may hold a number from an older topic list: find the run's place by its title, never by number alone.
  const no = whyEpisodeFor(laptop.topicNo)?.title_ur === laptop.title ? laptop.topicNo : WHY_TOPICS.find((t) => whyEpisodeFor(t.no)?.title_ur === laptop.title)?.no;
  const topic = no ? whyTopicByNo(no) : null;
  const episode = no ? whyEpisodeFor(no) : null;
  if (!topic || !episode) return false;
  const status: WhyRunStatus = laptop.state === "rendering" || laptop.state === "failed" ? "working" : laptop.state;
  db.prepare("INSERT INTO runs (id, day_key, topic_no, status, started_at, finished_at) VALUES (?, ?, ?, ?, ?, ?)").run(
    laptop.runId,
    laptop.day,
    topic.no,
    status,
    now.toISOString(),
    status === "published" ? now.toISOString() : null,
  );
  const made = laptop.state === "made" || laptop.state === "published";
  // An upload that already happened was approved then; a made video waits for the OK again.
  saveOutput(db, laptop.runId, {
    meta: whyMeta(topic, episode),
    approved: Boolean(laptop.youtubeUrl || laptop.facebookUrl),
    ...(laptop.seconds ? { video: { file: "video.mp4", seconds: laptop.seconds } } : {}),
    ...(laptop.youtubeUrl ? { youtubeUrl: laptop.youtubeUrl } : {}),
    ...(laptop.facebookUrl ? { facebookUrl: laptop.facebookUrl } : {}),
    ...(laptop.shortUrl ? { shortUrl: laptop.shortUrl } : {}),
  });
  for (const agent of ["topic", "script", "seo"] as const) setStep(db, laptop.runId, agent, "done", "Done before the desk restarted (kept on the laptop).", now);
  setStep(db, laptop.runId, "voice", made ? "done" : "active", made ? "Recorded on the laptop." : "The laptop is making this video.", now);
  setStep(db, laptop.runId, "animation", made ? "done" : laptop.state === "failed" ? "failed" : "waiting", made ? "Rendered on the laptop." : "The laptop is making this video.", now);
  setStep(db, laptop.runId, "quality", made ? "done" : "waiting", made ? "Passed on the laptop." : "Checks the finished video.", now);
  setStep(db, laptop.runId, "review", laptop.youtubeUrl ? "done" : made ? "blocked" : "waiting", laptop.youtubeUrl ? "Approved earlier." : made ? reviewMessage(laptop.runId) : "", now);
  setStep(db, laptop.runId, "youtube", laptop.youtubeUrl ? "done" : "waiting", laptop.youtubeUrl ? `Uploaded: ${laptop.youtubeUrl}` : "", now);
  setStep(db, laptop.runId, "facebook", laptop.facebookUrl ? "done" : "waiting", laptop.facebookUrl ? `Posted: ${laptop.facebookUrl}` : "", now);
  setStep(db, laptop.runId, "marketing", laptop.shortUrl ? "done" : "waiting", laptop.shortUrl ? `Short: ${laptop.shortUrl}` : "", now);
  setStep(db, laptop.runId, "head", status === "published" ? "done" : "active", "Brought back from the laptop after the desk restarted.", now);
  setTopic(db, topic.no, status === "published" ? "done" : "in_progress", laptop.runId, now, { youtube: laptop.youtubeUrl, facebook: laptop.facebookUrl });
  writeWhyReport(db, laptop.runId);
  return true;
}

export function whyLaptopNext(db: StudioDb, input: { busy: boolean; runs: LaptopRun[] }, now = new Date()) {
  let restored = 0;
  for (const laptop of input.runs) if (restoreWhyRun(db, laptop, now)) restored += 1;
  return { restored, missing: [] as string[], job: input.busy ? null : claimWhyJob(db, now) };
}

function reviewMessage(runId: string) {
  return `Waiting for your OK. Watch data\\why-studio\\${runId}\\video.mp4 on the laptop, then press Approve on the Home page.`;
}

export type WhyUpdate = {
  runId: string;
  agent: WhyAgentId;
  status: StepStatus;
  message?: string;
  video?: { file?: string; seconds?: number };
  url?: string;
  playlistUrl?: string;
  credits?: string[];
};

const LAPTOP_AGENTS: WhyAgentId[] = ["voice", "animation", "quality", "youtube", "facebook", "marketing"];

export function applyWhyUpdate(db: StudioDb, env: WhyEnv, update: WhyUpdate, now = new Date()) {
  const run = getWhyRun(db, update.runId);
  if (!run) return { ok: false as const, message: "That run does not exist." };
  if (!LAPTOP_AGENTS.includes(update.agent)) return { ok: false as const, message: "The worker cannot report for that agent." };
  setStep(db, run.id, update.agent, update.status, update.message || "", now);
  if (update.video) saveOutput(db, run.id, { video: update.video });
  if (update.credits?.length && run.output.meta) saveOutput(db, run.id, { meta: withPhotoCredits(run.output.meta, update.credits) });
  if (update.url && update.agent === "youtube") saveOutput(db, run.id, { youtubeUrl: update.url });
  if (update.url && update.agent === "facebook") saveOutput(db, run.id, { facebookUrl: update.url });
  if (update.url && update.agent === "marketing") saveOutput(db, run.id, { shortUrl: update.url });
  if (update.playlistUrl && update.agent === "marketing") saveOutput(db, run.id, { playlistUrl: update.playlistUrl });
  if (update.agent === "voice" && update.status === "done") setStep(db, run.id, "animation", "active", "Drawing the video.", now);
  if (update.agent === "quality" && update.status === "done") {
    db.prepare("UPDATE runs SET status = 'made' WHERE id = ? AND status = 'working'").run(run.id);
    const fresh = getWhyRun(db, run.id)!;
    if (mayPublish(db, fresh)) setStep(db, run.id, "review", "done", fresh.output.approved ? "Approved by you." : "Automatic publishing is on.", now);
    else {
      setStep(db, run.id, "review", "blocked", reviewMessage(run.id), now);
      for (const agent of ["youtube", "facebook"] as const) setStep(db, run.id, agent, "blocked", "Waiting for your OK on the Home page.", now);
    }
    if (!env.youtubeConnected) setStep(db, run.id, "youtube", "blocked", "The video is ready, but the Dunya Ki Sair channel is not connected.", now);
    if (!env.facebookConnected) setStep(db, run.id, "facebook", "blocked", "The video is ready, but the Dunya Ki Sair page is not connected.", now);
  }
  settle(db, run.id, now);
  return { ok: true as const, run: getWhyRun(db, run.id) };
}

/** Exposed for the upload routes: marks one step without the laptop. */
export function markWhyStep(db: StudioDb, runId: string, agent: WhyAgentId, status: StepStatus, message: string, now = new Date()) {
  setStep(db, runId, agent, status, message, now);
  writeWhyReport(db, runId);
}

function settle(db: StudioDb, runId: string, now: Date) {
  const run = getWhyRun(db, runId);
  if (!run) return;
  const steps = new Map(whyStepsOf(db, runId).map((step) => [step.agent, step]));
  if (steps.get("youtube")?.status === "done" && steps.get("facebook")?.status === "done" && run.status !== "published") {
    db.prepare("UPDATE runs SET status = 'published', finished_at = ? WHERE id = ?").run(now.toISOString(), runId);
    setTopic(db, run.topicNo, "done", runId, now, { youtube: run.output.youtubeUrl, facebook: run.output.facebookUrl });
    setStep(db, runId, "head", "done", "Today's video is made and published.", now);
  } else if ([...steps.values()].some((step) => step.status === "failed")) {
    setStep(db, runId, "head", "active", "An agent failed. The reason is in its line below.", now);
  }
  writeWhyReport(db, runId);
}

// ---------------- reports and views ----------------

const MARK: Record<StepStatus, string> = { done: "✔", active: "▶", waiting: "…", blocked: "⚠", failed: "✖" };

export function whyProgress(steps: WhyStep[]) {
  const done = steps.filter((step) => step.status === "done").reduce((sum, step) => sum + (BY_ID.get(step.agent)?.minutes || 0), 0);
  return { percent: Math.round((done / TOTAL) * 100), minutesLeft: TOTAL - done, minutesTotal: TOTAL };
}

export function writeWhyReport(db: StudioDb, runId: string) {
  const run = getWhyRun(db, runId);
  if (!run) return "";
  const topic = whyTopicByNo(run.topicNo);
  const steps = whyStepsOf(db, runId);
  const lines = [
    `Dunya Ki Sair report for ${run.dayKey}`,
    `Topic #${run.topicNo}: ${topic?.title || "Unknown"} (${topic?.category || ""})`,
    `Progress: ${whyProgress(steps).percent}% done.`,
    "",
    ...steps.map((step) => `${MARK[step.status]} ${BY_ID.get(step.agent)!.name}: ${step.message || (step.status === "waiting" ? "Waiting for its turn." : step.status)}`),
  ];
  const report = lines.join("\n");
  db.prepare("UPDATE runs SET report = ? WHERE id = ?").run(report, runId);
  return report;
}

export function whyCounts(db: StudioDb) {
  const one = (sql: string) => (db.prepare(sql).get() as { n: number }).n;
  const topicsDone = one("SELECT COUNT(*) AS n FROM topic_progress WHERE status = 'done'");
  return {
    made: one("SELECT COUNT(*) AS n FROM runs WHERE status IN ('made', 'published')"),
    published: one("SELECT COUNT(*) AS n FROM runs WHERE status = 'published'"),
    topicsDone,
    topicsTotal: WHY_TOPICS.length,
    topicsPending: WHY_TOPICS.length - topicsDone,
    scriptsWritten: writtenScripts(),
  };
}

/** The small, client-safe shape of Dunya Ki Sair's day. */
export function whyTodayView(db: StudioDb, now = new Date()) {
  const run = whyRunForDay(db, dayKey(now));
  const steps = run ? whyStepsOf(db, run.id) : null;
  const topic = run ? whyTopicByNo(run.topicNo) : nextWhyTopic(db);
  const episode = topic ? whyEpisodeFor(topic.no) : null;
  return {
    dayKey: dayKey(now),
    run: run ? { id: run.id, status: run.status, report: run.report, topicNo: run.topicNo, approved: Boolean(run.output.approved), youtubeUrl: run.output.youtubeUrl || null } : null,
    topic: topic ? { no: topic.no, title: topic.title, titleUr: episode?.title_ur || null, category: topic.category, scriptReady: Boolean(episode) } : null,
    steps: steps ? steps.map((step) => ({ agent: step.agent, name: BY_ID.get(step.agent)!.name, status: step.status, message: step.message })) : null,
    progress: steps ? whyProgress(steps) : { percent: 0, minutesLeft: TOTAL, minutesTotal: TOTAL },
    autoPublish: autoPublish(db),
    approvedCount: approvedCount(db),
    counts: whyCounts(db),
  };
}

export type WhyTodayView = ReturnType<typeof whyTodayView>;
