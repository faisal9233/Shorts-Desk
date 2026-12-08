import { join } from "path";
import { composeEpisode, dayKeyFrom, type KidsEpisodePlan } from "./compose";
import { assertKidsPath, openKidsDb } from "./db";
import { nextStage, STAGE_SPEC } from "./library";
import { completedFrameCount, saveEpisodeFiles, validatePicture } from "./package";
import type { KidsDiagnostic } from "./windows-diagnostic";

export type KidsReport = {
  status?: string;
  framesDone?: number;
  message?: string;
  testedOnWindows?: boolean;
  pictureSeconds?: number;
  audioSeconds?: number;
  workerCommit?: string;
  diagnostic?: KidsDiagnostic;
};

export type StoredEpisode = {
  plan: KidsEpisodePlan;
  status: string;
  createdAt: string;
  duplicate: boolean;
  framesDone: number;
  report: KidsReport | null;
};

export function kidsLocations(root = process.cwd()) {
  const db = process.env.SHORTS_KIDS_DB || join(root, "data", "kids-animation.sqlite");
  const media = process.env.SHORTS_KIDS_MEDIA || join(root, "data", "kids-episodes");
  assertKidsPath(db);
  assertKidsPath(media);
  return { db, media };
}

export function prepareToday(now = new Date(), root = process.cwd()): StoredEpisode {
  const { db, media } = kidsLocations(root);
  const dayKey = dayKeyFrom(now);
  const database = openKidsDb(db);
  try {
    const existing = database.prepare("SELECT payload_json, status, created_at, report_json FROM episodes WHERE day_key = ?").get(dayKey) as EpisodeRow | undefined;
    if (existing) {
      return storedFrom(existing, media, true);
    }
    const plan = composeEpisode(dayKey, "preview");
    const createdAt = now.toISOString();
    database.prepare("INSERT INTO episodes (id, day_key, stage, title, status, upload, payload_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)").run(
      plan.id,
      dayKey,
      plan.stage,
      plan.title,
      "prepared",
      0,
      JSON.stringify(plan),
      createdAt,
    );
    const files = saveEpisodeFiles(media, plan);
    return { plan, status: "prepared", createdAt, duplicate: false, framesDone: completedFrameCount(files.frames, plan.frames).done, report: null };
  } finally {
    database.close();
  }
}

export function readToday(now = new Date(), root = process.cwd()): StoredEpisode | null {
  const { db, media } = kidsLocations(root);
  const database = openKidsDb(db);
  try {
    const existing = database.prepare("SELECT payload_json, status, created_at, report_json FROM episodes WHERE day_key = ?").get(dayKeyFrom(now)) as EpisodeRow | undefined;
    if (!existing) return null;
    return storedFrom(existing, media, true);
  } finally {
    database.close();
  }
}

export function advanceToday(probe: { streams?: Array<Record<string, unknown>>; format?: { duration?: string } }, now = new Date(), root = process.cwd()) {
  const { db, media } = kidsLocations(root);
  const database = openKidsDb(db);
  try {
    const existing = database.prepare("SELECT id, payload_json FROM episodes WHERE day_key = ?").get(dayKeyFrom(now));
    if (!existing) throw new Error("Prepare today's episode before moving to the next stage.");
    const plan = JSON.parse(String(existing.payload_json)) as KidsEpisodePlan;
    const checked = validatePicture(probe, plan.frames);
    if (checked.audioStreams < 1 && plan.stage !== "preview") throw new Error("The longer episode needs its music track.");
    const following = nextStage(plan.stage);
    if (!following) return { plan, advanced: false as const };
    const next = composeEpisode(plan.dayKey, following);
    next.validatedStages = [...plan.validatedStages, plan.stage];
    database.prepare("UPDATE episodes SET id = ?, stage = ?, title = ?, status = ?, payload_json = ? WHERE day_key = ?").run(
      next.id,
      next.stage,
      next.title,
      "prepared",
      JSON.stringify(next),
      plan.dayKey,
    );
    saveEpisodeFiles(media, next);
    return { plan: next, advanced: true as const, checked };
  } finally {
    database.close();
  }
}

export function queueDailyEpisode(now = new Date(), root = process.cwd()): StoredEpisode {
  const { db, media } = kidsLocations(root);
  const dayKey = dayKeyFrom(now);
  const database = openKidsDb(db);
  try {
    const existing = database.prepare("SELECT payload_json, status, created_at, report_json FROM episodes WHERE day_key = ?").get(dayKey) as EpisodeRow | undefined;
    if (existing) {
      const current = storedFrom(existing, media, true);
      const replacePreview = current.status === "prepared" && (current.plan.stage === "preview" || current.plan.stage === "five");
      if (current.status === "blocked" || replacePreview) {
        const plan = current.plan.stage === "five" ? current.plan : composeEpisode(dayKey, "five");
        database.prepare("UPDATE episodes SET id = ?, stage = ?, title = ?, status = ?, upload = 0, payload_json = ? WHERE day_key = ?").run(
          plan.id,
          plan.stage,
          plan.title,
          "queued",
          JSON.stringify(plan),
          dayKey,
        );
        const files = saveEpisodeFiles(media, plan);
        return { plan, status: "queued", createdAt: current.createdAt, duplicate: false, framesDone: completedFrameCount(files.frames, plan.frames).done, report: current.report };
      }
      return current;
    }
    const plan = composeEpisode(dayKey, "five");
    const createdAt = now.toISOString();
    database.prepare("INSERT INTO episodes (id, day_key, stage, title, status, upload, payload_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)").run(
      plan.id,
      dayKey,
      plan.stage,
      plan.title,
      "queued",
      0,
      JSON.stringify(plan),
      createdAt,
    );
    const files = saveEpisodeFiles(media, plan);
    return { plan, status: "queued", createdAt, duplicate: false, framesDone: completedFrameCount(files.frames, plan.frames).done, report: null };
  } finally {
    database.close();
  }
}

export function recordKidsReport(input: {
  id: string;
  status: "rendering" | "complete" | "blocked" | "noted";
  framesDone: number;
  message: string;
  testedOnWindows: boolean;
  pictureSeconds?: number;
  audioSeconds?: number;
  workerCommit?: string;
  diagnostic?: KidsDiagnostic;
}, root = process.cwd()) {
  const { db } = kidsLocations(root);
  const database = openKidsDb(db);
  try {
    const existing = database.prepare("SELECT id, payload_json, status FROM episodes WHERE id = ?").get(input.id) as { id: string; payload_json: string; status: string } | undefined;
    if (!existing) return { accepted: false as const, message: "That episode is not on the kids desk." };
    const plan = JSON.parse(existing.payload_json) as KidsEpisodePlan;
    const report: KidsReport = {
      status: input.status,
      framesDone: input.framesDone,
      message: input.message,
      testedOnWindows: input.testedOnWindows,
      pictureSeconds: input.pictureSeconds,
      audioSeconds: input.audioSeconds,
      workerCommit: input.workerCommit,
      diagnostic: input.diagnostic,
    };
    if (!input.testedOnWindows) {
      database.prepare("UPDATE episodes SET report_json = ? WHERE id = ?").run(JSON.stringify(report), input.id);
      return { accepted: false as const, message: "The note was saved. The episode stays queued because Windows was not tested." };
    }
    if (input.status === "noted") {
      database.prepare("UPDATE episodes SET report_json = ? WHERE id = ?").run(JSON.stringify(report), input.id);
      return { accepted: true as const, message: input.message };
    }
    if (input.status === "complete") {
      const expected = plan.frames / plan.fps;
      const picture = Number(input.pictureSeconds);
      const sound = Number(input.audioSeconds);
      const matched = input.framesDone === plan.frames && Math.abs(picture - expected) <= 0.15 && Math.abs(sound - expected) <= 0.15;
      if (!matched) {
        report.status = "blocked";
        report.message = "The episode was not marked complete. The picture or soundtrack did not match the frame count.";
        database.prepare("UPDATE episodes SET status = ?, report_json = ? WHERE id = ?").run("blocked", JSON.stringify(report), input.id);
        return { accepted: false as const, message: report.message };
      }
      database.prepare("UPDATE episodes SET status = ?, report_json = ? WHERE id = ?").run("validated", JSON.stringify(report), input.id);
      return { accepted: true as const, message: "The episode is complete on the laptop. Nothing was uploaded." };
    }
    const status = input.status === "blocked" ? "blocked" : "rendering";
    database.prepare("UPDATE episodes SET status = ?, report_json = ? WHERE id = ?").run(status, JSON.stringify(report), input.id);
    return { accepted: true as const, message: input.message };
  } finally {
    database.close();
  }
}

export type HostCheckRecord = {
  testedOnWindows: boolean;
  readyToRender: boolean;
  workerCommit: string;
  updateMessage: string;
  reportedAt: string;
  checks: Array<{ name: string; status: "pass" | "fail" | "not_tested"; detail: string }>;
};

export function saveHostCheck(input: Omit<HostCheckRecord, "reportedAt">, root = process.cwd()) {
  const { db } = kidsLocations(root);
  const database = openKidsDb(db);
  try {
    ensureHostTable(database);
    const reportedAt = new Date().toISOString();
    const record: HostCheckRecord = { ...input, reportedAt };
    database.prepare("INSERT INTO host_check (id, payload_json, reported_at) VALUES (1, ?, ?) ON CONFLICT(id) DO UPDATE SET payload_json = excluded.payload_json, reported_at = excluded.reported_at").run(JSON.stringify(record), reportedAt);
    return record;
  } finally {
    database.close();
  }
}

export function readHostCheck(root = process.cwd()): HostCheckRecord | null {
  const { db } = kidsLocations(root);
  const database = openKidsDb(db);
  try {
    ensureHostTable(database);
    const row = database.prepare("SELECT payload_json FROM host_check WHERE id = 1").get() as { payload_json?: string } | undefined;
    if (!row?.payload_json) return null;
    const parsed = JSON.parse(row.payload_json) as HostCheckRecord;
    if (typeof parsed.testedOnWindows !== "boolean" || !Array.isArray(parsed.checks)) return null;
    return parsed;
  } catch {
    return null;
  } finally {
    database.close();
  }
}

export function ensureTodayEpisode(now = new Date(), root = process.cwd()): StoredEpisode {
  const { db, media } = kidsLocations(root);
  const dayKey = dayKeyFrom(now);
  const database = openKidsDb(db);
  try {
    const existing = database.prepare("SELECT payload_json, status, created_at, report_json FROM episodes WHERE day_key = ?").get(dayKey) as EpisodeRow | undefined;
    if (existing) return storedFrom(existing, media, true);
    const plan = composeEpisode(dayKey, "five");
    const createdAt = now.toISOString();
    try {
      database.prepare("INSERT INTO episodes (id, day_key, stage, title, status, upload, payload_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)").run(
        plan.id,
        dayKey,
        plan.stage,
        plan.title,
        "queued",
        0,
        JSON.stringify(plan),
        createdAt,
      );
    } catch {
      const raced = database.prepare("SELECT payload_json, status, created_at, report_json FROM episodes WHERE day_key = ?").get(dayKey) as EpisodeRow | undefined;
      if (raced) return storedFrom(raced, media, true);
      throw new Error("Today's episode could not be queued.");
    }
    return storedFrom({ payload_json: JSON.stringify(plan), status: "queued", created_at: createdAt, report_json: null }, media, false);
  } finally {
    database.close();
  }
}

export function episodeView(stored: StoredEpisode | null, now = new Date(), host: HostCheckRecord | null = null) {
  const stage = stored?.plan.stage ?? "five";
  const spec = STAGE_SPEC[stage];
  const episodeReport = stored?.report?.diagnostic?.testedOnWindows ? stored.report : null;
  const hostReport = host
    ? { testedOnWindows: host.testedOnWindows, diagnostic: { testedOnWindows: host.testedOnWindows, readyToRender: host.readyToRender, checks: host.checks } }
    : null;
  return {
    ready: Boolean(stored),
    dayKey: stored?.plan.dayKey ?? dayKeyFrom(now),
    id: stored?.plan.id ?? "",
    title: stored?.plan.title ?? "",
    summary: stored?.plan.summary ?? "",
    stage,
    stageLabel: spec.label,
    frames: spec.frames,
    framesDone: stored?.framesDone ?? 0,
    seconds: spec.seconds,
    upload: false as const,
    duplicate: stored?.duplicate ?? false,
    scenes: stored?.plan.scenes ?? [],
    characters: stored?.plan.characters.map((character) => character.name) ?? [],
    narration: "script-ready" as const,
    music: stored ? "ready" as const : "missing" as const,
    mouth: "Bunny's mouth follows the Piper narration when the voice timings are saved.",
    recovery: "Finished frames stay in the episode folder. A stopped render continues from the first missing frame, and a second render does not start while one is running.",
    render: renderLine(stored),
    productionStatus: stored?.status ?? "waiting",
    hostCheck: hostCheckLine(episodeReport || hostReport),
    workerCommit: host?.workerCommit || stored?.report?.workerCommit || "",
    updateMessage: host?.updateMessage || "",
  };
}

export function kidsDeskStatus(now = new Date(), root = process.cwd()) {
  const { db } = kidsLocations(root);
  const database = openKidsDb(db);
  try {
    const row = database.prepare("SELECT status, report_json FROM episodes WHERE day_key = ?").get(dayKeyFrom(now)) as { status: string; report_json?: string | null } | undefined;
    const host = readHostRow(database);
    if (!row) {
      return {
        status: "waiting",
        testedOnWindows: host?.testedOnWindows ?? null,
        readyToRender: host?.readyToRender ?? null,
        workerCommit: host?.workerCommit || null,
        updateMessage: host?.updateMessage || "",
        hostCheck: hostCheckLine(hostReport(host)),
      };
    }
    let report: KidsReport | null = null;
    if (row.report_json) {
      try {
        report = JSON.parse(row.report_json) as KidsReport;
      } catch {
        report = null;
      }
    }
    return {
      status: row.status,
      testedOnWindows: report?.testedOnWindows ?? host?.testedOnWindows ?? null,
      readyToRender: report?.diagnostic?.readyToRender ?? host?.readyToRender ?? null,
      workerCommit: host?.workerCommit || report?.workerCommit || null,
      updateMessage: host?.updateMessage || "",
      hostCheck: hostCheckLine(report?.diagnostic?.testedOnWindows ? report : hostReport(host)),
    };
  } finally {
    database.close();
  }
}

export function todayJob(now = new Date(), root = process.cwd()) {
  const stored = readToday(now, root);
  if (!stored) return null;
  if (stored.status !== "queued" && stored.status !== "rendering") return null;
  return { episode: stored.plan, framesDone: stored.framesDone, status: stored.status };
}

type EpisodeRow = { payload_json: string; status: string; created_at: string; report_json?: string | null };

function storedFrom(row: EpisodeRow, media: string, duplicate: boolean): StoredEpisode {
  const plan = JSON.parse(row.payload_json) as KidsEpisodePlan;
  const files = saveEpisodeFiles(media, plan);
  let report: KidsReport | null = null;
  if (row.report_json) {
    try {
      report = JSON.parse(row.report_json) as KidsReport;
    } catch {
      report = null;
    }
  }
  const counted = completedFrameCount(files.frames, plan.frames).done;
  return {
    plan,
    status: row.status,
    createdAt: String(row.created_at),
    duplicate,
    framesDone: Math.max(counted, Number(report?.framesDone || 0)),
    report,
  };
}

function renderLine(stored: StoredEpisode | null) {
  if (!stored) return "Today's episode has not been prepared.";
  if (stored.status === "validated") return "The laptop checked the picture and soundtrack. Nothing was uploaded.";
  if (stored.status === "queued") return "Today's episode is queued for the Windows laptop. Blender has not been started on this page.";
  if (stored.status === "rendering") return `${stored.framesDone} of ${stored.plan.frames} frames are reported. Finished frames stay on the laptop.`;
  if (stored.status === "blocked") return stored.report?.message || "The laptop reported a problem. The episode was not marked complete.";
  return `${stored.framesDone} of ${stored.plan.frames} frames are on disk. The laptop Blender job keeps them and does not upload.`;
}

function ensureHostTable(database: ReturnType<typeof openKidsDb>) {
  database.exec(`
    CREATE TABLE IF NOT EXISTS host_check (
      id INTEGER PRIMARY KEY CHECK (id = 1),
      payload_json TEXT NOT NULL,
      reported_at TEXT NOT NULL
    )
  `);
}

function readHostRow(database: ReturnType<typeof openKidsDb>) {
  try {
    ensureHostTable(database);
    const row = database.prepare("SELECT payload_json FROM host_check WHERE id = 1").get() as { payload_json?: string } | undefined;
    if (!row?.payload_json) return null;
    const parsed = JSON.parse(row.payload_json) as HostCheckRecord;
    if (typeof parsed.testedOnWindows !== "boolean" || !Array.isArray(parsed.checks)) return null;
    return parsed;
  } catch {
    return null;
  }
}

function hostReport(host: HostCheckRecord | null) {
  if (!host) return null;
  return { testedOnWindows: host.testedOnWindows, diagnostic: { testedOnWindows: host.testedOnWindows, readyToRender: host.readyToRender, checks: host.checks } };
}

function hostCheckLine(report: { diagnostic?: { testedOnWindows: boolean; checks: Array<{ name: string; status: string }> } } | null) {
  if (!report?.diagnostic) return "The Windows laptop has not sent a tool check yet.";
  if (!report.diagnostic.testedOnWindows) return "The last tool check did not run on Windows. Those results are not a laptop test.";
  const required = new Set(["blender", "ffmpeg", "ffprobe", "python", "dependencies", "piper", "storage", "write", "powershell", "renderDirectory"]);
  const failed = report.diagnostic.checks.filter((check) => required.has(check.name) && check.status !== "pass").map((check) => check.name);
  if (failed.length) return `The laptop check is missing a pass for ${failed.join(", ")}.`;
  const worker = report.diagnostic.checks.find((check) => check.name === "worker");
  if (worker?.status === "pass") return "The laptop checked Blender, FFmpeg, Python, storage, PowerShell, and the dashboard connection.";
  return "The laptop checked Blender, FFmpeg, Python, storage, and PowerShell. Dashboard connectivity was not a pass.";
}
