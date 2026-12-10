import { join } from "path";
import { composeEpisode, composeStoryEpisode, dayKeyFrom, type KidsEpisodePlan } from "./compose";
import { assertKidsPath, openKidsDb } from "./db";
import { measuredStage, nextStage, STAGE_SPEC } from "./library";
import { storyForDay } from "./stories";
import { MAX_EPISODE_SECONDS, MIN_EPISODE_SECONDS } from "./story-types";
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
  frames?: number;
  validationOk?: boolean;
  outputPath?: string;
  quality?: "final" | "draft" | "preview";
  stages?: Record<string, StudioStage>;
  voice?: VoiceNote;
  checks?: Array<{ name: string; ok: boolean; detail: string }>;
};

export type StudioStage = { status: "pending" | "running" | "done" | "failed"; detail?: string };
export type VoiceNote = { engine: string; license: string; commercialUse: boolean };
export const STUDIO_STAGES = ["story", "narration", "subtitles", "music", "render", "assemble", "validate"] as const;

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

/** Story ids already used on other days, so a story is never repeated. */
function usedStoryIds(database: ReturnType<typeof openKidsDb>, dayKey: string) {
  const rows = database.prepare("SELECT payload_json FROM episodes WHERE stage = 'story' AND day_key <> ?").all(dayKey) as Array<{ payload_json: string }>;
  const ids: string[] = [];
  for (const row of rows) {
    try {
      const id = (JSON.parse(row.payload_json) as KidsEpisodePlan).story?.id;
      if (id) ids.push(id);
    } catch {
      // A damaged row cannot block today's run.
    }
  }
  return ids;
}

function dailyPlan(database: ReturnType<typeof openKidsDb>, dayKey: string) {
  return composeStoryEpisode(dayKey, storyForDay(dayKey, usedStoryIds(database, dayKey)));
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
      const replacePreview = current.status === "prepared" && ["preview", "five", "story"].includes(current.plan.stage);
      if (current.status === "blocked" || replacePreview) {
        // A blocked story is retried as it is, so the laptop continues from its finished frames.
        const plan = current.plan.stage === "story" ? current.plan : dailyPlan(database, dayKey);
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
    const plan = dailyPlan(database, dayKey);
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
  frames?: number;
  validationOk?: boolean;
  outputPath?: string;
  quality?: "final" | "draft" | "preview";
  stages?: Record<string, StudioStage>;
  voice?: VoiceNote;
  checks?: Array<{ name: string; ok: boolean; detail: string }>;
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
      frames: input.frames,
      validationOk: input.validationOk,
      outputPath: input.outputPath,
      quality: input.quality,
      stages: input.stages,
      voice: input.voice,
      checks: input.checks,
    };
    const measured = measuredStage(plan.stage);
    if (measured && input.testedOnWindows && input.frames && input.frames !== plan.frames) {
      // The narrated length is only known after the laptop speaks the story.
      plan.frames = input.frames;
      plan.seconds = Math.round((input.frames / plan.fps) * 1000) / 1000;
      database.prepare("UPDATE episodes SET payload_json = ? WHERE id = ?").run(JSON.stringify(plan), input.id);
    }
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
      const lengthOk = !measured || (expected >= MIN_EPISODE_SECONDS && expected <= MAX_EPISODE_SECONDS);
      const checked = !measured || (input.validationOk === true && input.quality === "final");
      const matched = lengthOk && checked && input.framesDone === plan.frames && Math.abs(picture - expected) <= 0.15 && Math.abs(sound - expected) <= 0.15;
      if (!matched) {
        report.status = "blocked";
        report.message = !lengthOk
          ? `The episode was not marked complete. It lasts ${expected.toFixed(1)} seconds; story episodes must be 5 to 10 minutes.`
          : !checked
            ? "The episode was not marked complete. The final-quality MP4 did not pass every check."
            : "The episode was not marked complete. The picture or soundtrack did not match the frame count.";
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
    const plan = dailyPlan(database, dayKey);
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

export type HistoryEntry = {
  dayKey: string;
  id: string;
  title: string;
  titleHi: string;
  stage: string;
  status: string;
  seconds: number;
  outputPath: string;
  createdAt: string;
};

export function listHistory(limit = 14, root = process.cwd()): HistoryEntry[] {
  const { db } = kidsLocations(root);
  const database = openKidsDb(db);
  try {
    const rows = database.prepare("SELECT day_key, payload_json, status, created_at, report_json FROM episodes ORDER BY day_key DESC LIMIT ?").all(limit) as Array<EpisodeRow & { day_key: string }>;
    return rows.flatMap((row) => {
      try {
        const plan = JSON.parse(row.payload_json) as KidsEpisodePlan;
        const report = row.report_json ? (JSON.parse(row.report_json) as KidsReport) : null;
        return [{
          dayKey: String(row.day_key),
          id: plan.id,
          title: plan.title,
          titleHi: plan.titleHi ?? "",
          stage: plan.stage,
          status: row.status,
          seconds: plan.seconds,
          outputPath: row.status === "validated" ? report?.outputPath ?? "" : "",
          createdAt: String(row.created_at),
        }];
      } catch {
        return [];
      }
    });
  } finally {
    database.close();
  }
}

type PipelineItem = { key: string; label: string; status: "waiting" | "running" | "done" | "failed"; detail: string };

function studioPipeline(stored: StoredEpisode | null, host: HostCheckRecord | null): PipelineItem[] {
  const plan = stored?.plan;
  const story = plan?.story;
  const stages = stored?.report?.stages ?? {};
  const fromStage = (key: string, label: string, waiting: string): PipelineItem => {
    const entry = stages[key];
    if (!entry || entry.status === "pending") return { key, label, status: "waiting", detail: waiting };
    return { key, label, status: entry.status, detail: entry.detail ?? "" };
  };
  const lines = story ? story.scenes.reduce((sum, scene) => sum + scene.lines.length, 0) : 0;
  const places = story ? Array.from(new Set(story.scenes.map((scene) => scene.place.replace("_", " ")))).join(", ") : "";
  const workerOk = host?.testedOnWindows && host.readyToRender;
  const validated = stored?.status === "validated";
  return [
    story
      ? { key: "story", label: "Story", status: "done", detail: `${story.titleHi} (${story.titleEn}), ${lines} Hindi lines` }
      : { key: "story", label: "Story", status: "waiting", detail: "Press START DAILY AI RUN to write today's story." },
    story
      ? { key: "scenes", label: "Scenes", status: "done", detail: `${story.scenes.length} scenes: ${places}` }
      : { key: "scenes", label: "Scenes", status: "waiting", detail: "" },
    plan
      ? { key: "characters", label: "Characters", status: "done", detail: plan.characters.map((character) => character.name).join(", ") }
      : { key: "characters", label: "Characters", status: "waiting", detail: "" },
    fromStage("narration", "Hindi narration", "The laptop speaks the lines with the Hindi Piper voices."),
    fromStage("subtitles", "Hindi subtitles", "Written from the measured narration timings."),
    fromStage("music", "Music and sound effects", "Original music, ambience, and effects are mixed on the laptop."),
    fromStage("render", "3D render", "Blender renders 1920x1080 frames at 24 fps."),
    {
      key: "worker",
      label: "Windows worker",
      status: !host ? "waiting" : workerOk ? "done" : "failed",
      detail: !host ? "The laptop has not checked in yet." : workerOk ? `Ready${host.workerCommit ? ` (${host.workerCommit.slice(0, 7)})` : ""}` : "The last laptop check did not pass.",
    },
    validated
      ? { key: "video", label: "Final video", status: "done", detail: stored?.report?.outputPath || "Saved on the laptop." }
      : stored?.report?.stages?.validate?.status === "failed"
        ? { key: "video", label: "Final video", status: "failed", detail: stages.validate?.detail ?? "" }
        : fromStage("assemble", "Final video", "H.264 + AAC MP4, checked before it is marked complete."),
  ];
}

export function episodeView(stored: StoredEpisode | null, now = new Date(), host: HostCheckRecord | null = null, history: HistoryEntry[] = []) {
  const stage = stored?.plan.stage ?? "story";
  const spec = STAGE_SPEC[stage];
  const measured = measuredStage(stage);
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
    frames: measured && stored ? stored.plan.frames : spec.frames,
    framesDone: stored?.framesDone ?? 0,
    seconds: measured && stored ? stored.plan.seconds : spec.seconds,
    measuredLength: measured && Boolean(stored?.report?.frames),
    titleHi: stored?.plan.titleHi ?? "",
    language: stored?.plan.language ?? "en",
    moralHi: stored?.plan.story?.moralHi ?? "",
    resolution: "1920x1080, 16:9, 24 fps, H.264 + AAC",
    outputPath: stored?.report?.outputPath ?? "",
    quality: stored?.report?.quality ?? "",
    voice: stored?.report?.voice ?? null,
    checks: stored?.report?.checks ?? [],
    error: stored?.status === "blocked" ? stored.report?.message ?? "" : "",
    pipeline: studioPipeline(stored, host),
    history,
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
