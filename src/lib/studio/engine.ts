import { randomUUID } from "crypto";
import { AGENTS, AGENT_BY_ID, TOTAL_MINUTES, type AgentId, type StepStatus } from "./agents";
import { thumbnailSvg, writeMeta, writeScript, type VideoMeta, type VideoScript } from "./content";
import type { StudioDb } from "./db";
import { TOPICS, topicByNo, type StudioTopic } from "./topics";
import { lessonFor } from "./lessons";

export type IssueArea = "home" | "social" | "videos" | "topics" | "agents";

/** What the desk knows about the outside world at the moment of the call. */
export type StudioEnv = {
  youtubeConnected: boolean;
  facebookConnected: boolean;
  workerOnline: boolean;
};

export type RunStatus = "working" | "made" | "published" | "failed";

export type RunOutput = {
  script?: VideoScript;
  meta?: VideoMeta;
  thumbnailSvg?: string;
  video?: { file?: string; seconds?: number };
  youtubeUrl?: string;
  facebookUrl?: string;
  /** Set by the Marketing Agent. */
  shortUrl?: string;
  playlistUrl?: string;
};

export type Step = { agent: AgentId; status: StepStatus; message: string; startedAt: string | null; finishedAt: string | null };

export type Run = {
  id: string;
  dayKey: string;
  topicNo: number;
  status: RunStatus;
  startedAt: string;
  finishedAt: string | null;
  output: RunOutput;
  report: string;
};

export type Issue = {
  id: number;
  area: IssueArea;
  agent: AgentId | null;
  title: string;
  detail: string;
  runId: string | null;
  createdAt: string;
  resolvedAt: string | null;
};

/** The studio's day follows Pakistan time, so "today" matches the owner's clock. */
export function dayKey(now: Date) {
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Karachi", year: "numeric", month: "2-digit", day: "2-digit" }).format(now);
  return parts;
}

type RunRow = { id: string; day_key: string; topic_no: number; status: string; started_at: string; finished_at: string | null; output_json: string; report: string };
type StepRow = { agent: string; status: string; message: string; started_at: string | null; finished_at: string | null };
type IssueRow = { id: number; area: string; agent: string | null; title: string; detail: string; run_id: string | null; created_at: string; resolved_at: string | null };

function toRun(row: RunRow): Run {
  return {
    id: row.id,
    dayKey: row.day_key,
    topicNo: row.topic_no,
    status: row.status as RunStatus,
    startedAt: row.started_at,
    finishedAt: row.finished_at,
    output: JSON.parse(row.output_json || "{}") as RunOutput,
    report: row.report,
  };
}

function toIssue(row: IssueRow): Issue {
  return {
    id: row.id,
    area: row.area as IssueArea,
    agent: (row.agent as AgentId) || null,
    title: row.title,
    detail: row.detail,
    runId: row.run_id,
    createdAt: row.created_at,
    resolvedAt: row.resolved_at,
  };
}

export function getRun(db: StudioDb, id: string) {
  const row = db.prepare("SELECT * FROM runs WHERE id = ?").get(id) as RunRow | undefined;
  return row ? toRun(row) : null;
}

export function runForDay(db: StudioDb, key: string) {
  const row = db.prepare("SELECT * FROM runs WHERE day_key = ?").get(key) as RunRow | undefined;
  return row ? toRun(row) : null;
}

export function listRuns(db: StudioDb, limit = 60) {
  return (db.prepare("SELECT * FROM runs ORDER BY started_at DESC LIMIT ?").all(limit) as RunRow[]).map(toRun);
}

export function stepsOf(db: StudioDb, runId: string): Step[] {
  const rows = db.prepare("SELECT agent, status, message, started_at, finished_at FROM steps WHERE run_id = ?").all(runId) as StepRow[];
  const byId = new Map(rows.map((row) => [row.agent, row]));
  return AGENTS.map((agent) => {
    const row = byId.get(agent.id);
    return {
      agent: agent.id,
      status: (row?.status as StepStatus) || "waiting",
      message: row?.message || "",
      startedAt: row?.started_at || null,
      finishedAt: row?.finished_at || null,
    };
  });
}

function setStep(db: StudioDb, runId: string, agent: AgentId, status: StepStatus, message: string, now: Date) {
  const at = now.toISOString();
  const current = db.prepare("SELECT started_at FROM steps WHERE run_id = ? AND agent = ?").get(runId, agent) as { started_at: string | null } | undefined;
  const started = current?.started_at || (status === "waiting" ? null : at);
  const finished = status === "done" || status === "failed" ? at : null;
  db.prepare(
    "INSERT INTO steps (run_id, agent, status, message, started_at, finished_at) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(run_id, agent) DO UPDATE SET status = excluded.status, message = excluded.message, started_at = excluded.started_at, finished_at = excluded.finished_at",
  ).run(runId, agent, status, message, started, finished);
}

function saveOutput(db: StudioDb, runId: string, patch: Partial<RunOutput>) {
  const run = getRun(db, runId);
  if (!run) return;
  db.prepare("UPDATE runs SET output_json = ? WHERE id = ?").run(JSON.stringify({ ...run.output, ...patch }), runId);
}

// ---------------- issues ----------------

export function addIssue(db: StudioDb, input: { area: IssueArea; agent?: AgentId | null; title: string; detail: string; runId?: string | null }, now = new Date()) {
  const open = db.prepare("SELECT id FROM issues WHERE area = ? AND title = ? AND resolved_at IS NULL").get(input.area, input.title) as { id: number } | undefined;
  if (open) {
    db.prepare("UPDATE issues SET detail = ?, run_id = COALESCE(?, run_id) WHERE id = ?").run(input.detail, input.runId || null, open.id);
    return open.id;
  }
  const result = db
    .prepare("INSERT INTO issues (area, agent, title, detail, run_id, created_at) VALUES (?, ?, ?, ?, ?, ?)")
    .run(input.area, input.agent || null, input.title, input.detail, input.runId || null, now.toISOString());
  return Number(result.lastInsertRowid);
}

export function resolveIssue(db: StudioDb, id: number, now = new Date()) {
  return db.prepare("UPDATE issues SET resolved_at = ? WHERE id = ? AND resolved_at IS NULL").run(now.toISOString(), id).changes > 0;
}

function resolveByTitle(db: StudioDb, area: IssueArea, title: string, now: Date) {
  db.prepare("UPDATE issues SET resolved_at = ? WHERE area = ? AND title = ? AND resolved_at IS NULL").run(now.toISOString(), area, title);
}

export function listIssues(db: StudioDb, which: "open" | "all" = "open") {
  const sql = which === "open" ? "SELECT * FROM issues WHERE resolved_at IS NULL ORDER BY created_at DESC" : "SELECT * FROM issues ORDER BY created_at DESC LIMIT 200";
  return (db.prepare(sql).all() as IssueRow[]).map(toIssue);
}

const ISSUE = {
  youtube: "YouTube is not connected",
  facebook: "Facebook is not connected",
  worker: "The laptop worker is offline",
  topicsDone: "All 1000 topics are finished",
  noLesson: "The next topic's lesson is not written yet",
} as const;

/** Opens or closes the issues that depend on connections, so the Issues tab always matches reality. */
export function checkConnections(db: StudioDb, env: StudioEnv, now = new Date()) {
  if (env.youtubeConnected) resolveByTitle(db, "social", ISSUE.youtube, now);
  else addIssue(db, { area: "social", agent: "youtube", title: ISSUE.youtube, detail: "Connect the YouTube channel on the Social tab. Until then the YouTube Agent cannot upload." }, now);
  if (env.facebookConnected) resolveByTitle(db, "social", ISSUE.facebook, now);
  else addIssue(db, { area: "social", agent: "facebook", title: ISSUE.facebook, detail: "Connect the Facebook page on the Social tab. Until then the Facebook Agent cannot publish." }, now);
  if (env.workerOnline) resolveByTitle(db, "agents", ISSUE.worker, now);
  else addIssue(db, { area: "agents", agent: "animation", title: ISSUE.worker, detail: "Voice, animation and quality checks run on the Windows laptop. Turn the laptop on and sign in; the worker starts by itself." }, now);
}

// ---------------- topics ----------------

export function topicStatus(db: StudioDb) {
  const rows = db.prepare("SELECT topic_no, status, completed_at, youtube_url, facebook_url FROM topic_progress").all() as Array<{
    topic_no: number;
    status: string;
    completed_at: string | null;
    youtube_url: string | null;
    facebook_url: string | null;
  }>;
  return new Map(rows.map((row) => [row.topic_no, row]));
}

export function nextTopic(db: StudioDb): StudioTopic | null {
  const taken = topicStatus(db);
  return TOPICS.find((topic) => {
    const state = taken.get(topic.no)?.status;
    return state !== "done" && state !== "in_progress";
  }) || null;
}

function setTopic(db: StudioDb, no: number, status: "in_progress" | "done" | "pending", runId: string | null, now: Date, urls: { youtube?: string; facebook?: string } = {}) {
  db.prepare(
    "INSERT INTO topic_progress (topic_no, status, run_id, completed_at, youtube_url, facebook_url) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(topic_no) DO UPDATE SET status = excluded.status, run_id = excluded.run_id, completed_at = excluded.completed_at, youtube_url = COALESCE(excluded.youtube_url, topic_progress.youtube_url), facebook_url = COALESCE(excluded.facebook_url, topic_progress.facebook_url)",
  ).run(no, status, runId, status === "done" ? now.toISOString() : null, urls.youtube || null, urls.facebook || null);
}

// ---------------- the daily run ----------------

export function startToday(db: StudioDb, env: StudioEnv, now = new Date()): { run: Run | null; duplicate: boolean; message: string } {
  const key = dayKey(now);
  const existing = runForDay(db, key);
  checkConnections(db, env, now);
  if (existing) {
    return { run: existing, duplicate: true, message: "Today's video is already in progress. The studio makes one video a day." };
  }
  const topic = nextTopic(db);
  if (!topic) {
    addIssue(db, { area: "topics", agent: "topic", title: ISSUE.topicsDone, detail: "Every topic in the list has a video. Add new topics to keep going." }, now);
    return { run: null, duplicate: false, message: "All 1000 topics are done. Add more topics to continue." };
  }
  if (!lessonFor(topic.no)) {
    addIssue(db, { area: "topics", agent: "script", title: ISSUE.noLesson, detail: `Topic #${topic.no} (${topic.title}) has no written lesson yet, so no video was made. Ask for the next lessons to be written.` }, now);
    return { run: null, duplicate: false, message: `Topic #${topic.no} ${topic.title} has no written lesson yet, so today's video was not started. See the Issues tab.` };
  }
  resolveByTitle(db, "topics", ISSUE.noLesson, now);
  const id = randomUUID();
  db.prepare("INSERT INTO runs (id, day_key, topic_no, status, started_at) VALUES (?, ?, ?, 'working', ?)").run(id, key, topic.no, now.toISOString());
  for (const agent of AGENTS) setStep(db, id, agent.id, "waiting", "", now);
  setStep(db, id, "head", "active", `Started today's work and gave each agent its task.`, now);
  setTopic(db, topic.no, "in_progress", id, now);

  // Work done here on the desk, right away.
  setStep(db, id, "topic", "done", `Picked topic #${topic.no}: ${topic.title} (${topic.category}).`, now);
  const script = writeScript(topic);
  setStep(db, id, "script", "done", `Wrote a ${script.minutes}-minute script with ${script.parts.length} parts and ${script.quiz.length} quiz questions.`, now);
  const meta = writeMeta(topic, script);
  setStep(db, id, "seo", "done", `Title, description, ${meta.tags.length} tags and ${meta.hashtags.length} hashtags are ready.`, now);
  const svg = thumbnailSvg(topic);
  setStep(db, id, "thumbnail", "done", "Thumbnail layout is ready. The laptop adds the character art.", now);
  saveOutput(db, id, { script, meta, thumbnailSvg: svg });

  // Work handed to the laptop and the platforms.
  setStep(db, id, "voice", "waiting", env.workerOnline ? "Queued for the laptop worker." : "Waiting for the laptop worker to come online.", now);
  setStep(db, id, "animation", "waiting", "Starts after the voices are recorded.", now);
  setStep(db, id, "quality", "waiting", "Checks the finished video.", now);
  setStep(db, id, "youtube", "waiting", env.youtubeConnected ? "Uploads when the video passes the quality check." : "YouTube is not connected yet.", now);
  setStep(db, id, "facebook", "waiting", env.facebookConnected ? "Publishes when the video passes the quality check." : "Facebook is not connected yet.", now);
  setStep(db, id, "marketing", "waiting", "Starts after the YouTube upload: playlist, Short and chapters.", now);
  writeReport(db, id, now);
  return { run: getRun(db, id), duplicate: false, message: `Started today's work: #${topic.no} ${topic.title}.` };
}

/** The laptop worker asks for work. It gets the oldest run whose voice step has not started. */
export function claimLaptopJob(db: StudioDb, now = new Date()) {
  const row = db
    .prepare("SELECT r.* FROM runs r JOIN steps s ON s.run_id = r.id AND s.agent = 'voice' WHERE r.status = 'working' AND s.status = 'waiting' ORDER BY r.started_at LIMIT 1")
    .get() as RunRow | undefined;
  if (!row) return null;
  const run = toRun(row);
  setStep(db, run.id, "voice", "active", "The laptop worker is recording the voices.", now);
  writeReport(db, run.id, now);
  return { runId: run.id, day: run.dayKey, topic: topicByNo(run.topicNo), lesson: lessonFor(run.topicNo), script: run.output.script, meta: run.output.meta, thumbnailSvg: run.output.thumbnailSvg };
}

// ---------------- the laptop keeps the desk's memory ----------------
// Render's free disk is wiped on every restart. The laptop keeps each job it got,
// so after a restart the desk learns its runs back from the laptop instead of starting over.

export type LaptopRunState = "rendering" | "made" | "published" | "failed";
export type LaptopRun = { runId: string; day: string; topicNo: number; state: LaptopRunState; title?: string; youtubeUrl?: string; facebookUrl?: string; shortUrl?: string; seconds?: number };
export type LaptopJob = { runId: string; day: string; topic: { no: number }; script?: VideoScript; meta?: VideoMeta; thumbnailSvg?: string };

/** Runs the laptop has that this desk does not know (it restarted since). */
export function missingLaptopRuns(db: StudioDb, runs: LaptopRun[]) {
  return runs.filter((run) => !getRun(db, run.runId) && !runForDay(db, run.day)).map((run) => run.runId);
}

export function restoreLaptopRun(db: StudioDb, env: StudioEnv, job: LaptopJob, laptop: LaptopRun, now = new Date()) {
  if (getRun(db, job.runId) || runForDay(db, job.day)) return false;
  const topic = topicByNo(job.topic.no);
  if (!topic || !job.script || !job.meta) return false;
  // A failed laptop render is retried by the laptop, so the run stays open ("working") until it is made.
  const status: RunStatus = laptop.state === "rendering" || laptop.state === "failed" ? "working" : laptop.state;
  db.prepare("INSERT INTO runs (id, day_key, topic_no, status, started_at, finished_at) VALUES (?, ?, ?, ?, ?, ?)").run(
    job.runId,
    job.day,
    topic.no,
    status,
    now.toISOString(),
    status === "published" ? now.toISOString() : null,
  );
  saveOutput(db, job.runId, {
    script: job.script,
    meta: job.meta,
    thumbnailSvg: job.thumbnailSvg,
    ...(laptop.seconds ? { video: { file: "video.mp4", seconds: laptop.seconds } } : {}),
    ...(laptop.youtubeUrl ? { youtubeUrl: laptop.youtubeUrl } : {}),
    ...(laptop.facebookUrl ? { facebookUrl: laptop.facebookUrl } : {}),
    ...(laptop.shortUrl ? { shortUrl: laptop.shortUrl } : {}),
  });
  for (const agent of ["topic", "script", "seo", "thumbnail"] as const) setStep(db, job.runId, agent, "done", "Done before the desk restarted (kept on the laptop).", now);
  const made = laptop.state === "made" || laptop.state === "published";
  if (laptop.state === "failed") {
    setStep(db, job.runId, "animation", "failed", "The laptop render failed before the desk restarted.", now);
  } else {
    setStep(db, job.runId, "voice", made ? "done" : "active", made ? "Recorded on the laptop." : "The laptop is making this video.", now);
    setStep(db, job.runId, "animation", made ? "done" : "waiting", made ? "Rendered on the laptop." : "The laptop is making this video.", now);
    setStep(db, job.runId, "quality", made ? "done" : "waiting", made ? "Passed on the laptop." : "Checks the finished video.", now);
  }
  setStep(db, job.runId, "youtube", laptop.youtubeUrl ? "done" : "waiting", laptop.youtubeUrl ? `Uploaded: ${laptop.youtubeUrl}` : env.youtubeConnected ? "Uploads when the video passes the quality check." : "YouTube is not connected yet.", now);
  setStep(db, job.runId, "facebook", laptop.facebookUrl ? "done" : "waiting", laptop.facebookUrl ? `Posted: ${laptop.facebookUrl}` : env.facebookConnected ? "Publishes when the video passes the quality check." : "Facebook is not connected yet.", now);
  setStep(db, job.runId, "marketing", laptop.shortUrl ? "done" : "waiting", laptop.shortUrl ? `Short: ${laptop.shortUrl}` : "Starts after the YouTube upload: playlist, Short and chapters.", now);
  setStep(db, job.runId, "head", status === "published" ? "done" : "active", "Brought back from the laptop after the desk restarted.", now);
  setTopic(db, topic.no, status === "published" ? "done" : "in_progress", job.runId, now, { youtube: laptop.youtubeUrl, facebook: laptop.facebookUrl });
  writeReport(db, job.runId, now);
  return true;
}

/**
 * The laptop asks for work. Runs the desk forgot come back first; then, when the laptop is free,
 * it gets the video the owner started with "Start today's work". Nothing starts by itself.
 */
export function laptopNext(db: StudioDb, env: StudioEnv, input: { busy: boolean; runs: LaptopRun[] }, now = new Date()) {
  const missing = missingLaptopRuns(db, input.runs);
  if (missing.length || input.busy) return { job: null, missing };
  return { job: claimLaptopJob(db, now), missing };
}

export type WorkerUpdate = {
  runId: string;
  agent: AgentId;
  status: StepStatus;
  message?: string;
  video?: { file?: string; seconds?: number };
  url?: string;
  playlistUrl?: string;
};

const WORKER_AGENTS: AgentId[] = ["voice", "animation", "quality", "youtube", "facebook", "thumbnail", "marketing"];
const SOCIAL_AGENTS: AgentId[] = ["youtube", "facebook", "marketing"];

export function applyWorkerUpdate(db: StudioDb, env: StudioEnv, update: WorkerUpdate, now = new Date()) {
  const run = getRun(db, update.runId);
  if (!run) return { ok: false as const, message: "That run does not exist." };
  if (!WORKER_AGENTS.includes(update.agent)) return { ok: false as const, message: "The worker cannot report for that agent." };
  const spec = AGENT_BY_ID.get(update.agent)!;
  setStep(db, run.id, update.agent, update.status, update.message || "", now);
  if (update.video) saveOutput(db, run.id, { video: update.video });
  if (update.url && update.agent === "youtube") saveOutput(db, run.id, { youtubeUrl: update.url });
  if (update.url && update.agent === "facebook") saveOutput(db, run.id, { facebookUrl: update.url });
  if (update.url && update.agent === "marketing") saveOutput(db, run.id, { shortUrl: update.url });
  if (update.playlistUrl && update.agent === "marketing") saveOutput(db, run.id, { playlistUrl: update.playlistUrl });
  if (update.status === "failed") {
    addIssue(
      db,
      {
        area: SOCIAL_AGENTS.includes(update.agent) ? "social" : "videos",
        agent: update.agent,
        title: `${spec.name} failed`,
        detail: update.message || "No message was sent with the failure.",
        runId: run.id,
      },
      now,
    );
  }
  if (update.agent === "voice" && update.status === "done") setStep(db, run.id, "animation", "waiting", "Queued for the laptop worker.", now);
  if (update.agent === "quality" && update.status === "done") {
    db.prepare("UPDATE runs SET status = 'made' WHERE id = ? AND status = 'working'").run(run.id);
    if (!env.youtubeConnected) setStep(db, run.id, "youtube", "blocked", "The video is ready, but YouTube is not connected.", now);
    if (!env.facebookConnected) setStep(db, run.id, "facebook", "blocked", "The video is ready, but Facebook is not connected.", now);
  }
  settle(db, run.id, now);
  return { ok: true as const, run: getRun(db, run.id) };
}

/** Finishes the run when both uploads are done, and keeps the head agent's report current. */
function settle(db: StudioDb, runId: string, now: Date) {
  const run = getRun(db, runId);
  if (!run) return;
  const steps = new Map(stepsOf(db, runId).map((step) => [step.agent, step]));
  const youtube = steps.get("youtube")?.status === "done";
  const facebook = steps.get("facebook")?.status === "done";
  if (youtube && facebook && run.status !== "published") {
    db.prepare("UPDATE runs SET status = 'published', finished_at = ? WHERE id = ?").run(now.toISOString(), runId);
    setTopic(db, run.topicNo, "done", runId, now, { youtube: run.output.youtubeUrl, facebook: run.output.facebookUrl });
    setStep(db, runId, "head", "done", "Today's video is made and published. Report sent.", now);
  } else if ([...steps.values()].some((step) => step.status === "failed")) {
    setStep(db, runId, "head", "active", "An agent failed. The problem is on the Issues tab.", now);
  }
  writeReport(db, runId, now);
}

// ---------------- progress, reports and counts ----------------

export function progressOf(steps: Step[]) {
  let done = 0;
  for (const step of steps) if (step.status === "done") done += AGENT_BY_ID.get(step.agent)!.minutes;
  const percent = Math.round((done / TOTAL_MINUTES) * 100);
  return { percent, minutesLeft: TOTAL_MINUTES - done, minutesTotal: TOTAL_MINUTES };
}

const MARK: Record<StepStatus, string> = { done: "✔", active: "▶", waiting: "…", blocked: "⚠", failed: "✖" };

export function writeReport(db: StudioDb, runId: string, now = new Date()) {
  const run = getRun(db, runId);
  if (!run) return "";
  const topic = topicByNo(run.topicNo);
  const steps = stepsOf(db, runId);
  const progress = progressOf(steps);
  const open = listIssues(db, "open");
  const lines = [
    `Daily report for ${run.dayKey}`,
    `Topic #${run.topicNo}: ${topic?.title || "Unknown"} (${topic?.category || ""})`,
    `Progress: ${progress.percent}% done, about ${progress.minutesLeft} minutes of work left.`,
    "",
    ...steps.map((step) => `${MARK[step.status]} ${AGENT_BY_ID.get(step.agent)!.name}: ${step.message || (step.status === "waiting" ? "Waiting for its turn." : step.status)}`),
    "",
    open.length ? `Open issues: ${open.length}. ${open.slice(0, 3).map((issue) => issue.title).join("; ")}.` : "No open issues.",
  ];
  const report = lines.join("\n");
  db.prepare("UPDATE runs SET report = ? WHERE id = ?").run(report, runId);
  void now;
  return report;
}

export function counts(db: StudioDb) {
  const made = (db.prepare("SELECT COUNT(*) AS n FROM runs WHERE status IN ('made', 'published')").get() as { n: number }).n;
  const published = (db.prepare("SELECT COUNT(*) AS n FROM runs WHERE status = 'published'").get() as { n: number }).n;
  const pending = (db.prepare("SELECT COUNT(*) AS n FROM runs WHERE status IN ('working', 'made', 'failed')").get() as { n: number }).n;
  const topicsDone = (db.prepare("SELECT COUNT(*) AS n FROM topic_progress WHERE status = 'done'").get() as { n: number }).n;
  const topicsActive = (db.prepare("SELECT COUNT(*) AS n FROM topic_progress WHERE status = 'in_progress'").get() as { n: number }).n;
  return { made, published, pending, topicsDone, topicsActive, topicsPending: TOPICS.length - topicsDone, topicsTotal: TOPICS.length };
}

export function todaySnapshot(db: StudioDb, now = new Date()) {
  const run = runForDay(db, dayKey(now));
  const steps = run ? stepsOf(db, run.id) : null;
  return {
    dayKey: dayKey(now),
    run,
    topic: run ? topicByNo(run.topicNo) || null : nextTopic(db),
    steps,
    progress: steps ? progressOf(steps) : { percent: 0, minutesLeft: TOTAL_MINUTES, minutesTotal: TOTAL_MINUTES },
  };
}
