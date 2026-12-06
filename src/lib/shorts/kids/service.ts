import { join } from "path";
import { composeEpisode, dayKeyFrom, type KidsEpisodePlan } from "./compose";
import { assertKidsPath, openKidsDb } from "./db";
import { nextStage, STAGE_SPEC } from "./library";
import { completedFrameCount, saveEpisodeFiles, validatePicture } from "./package";

export type StoredEpisode = {
  plan: KidsEpisodePlan;
  status: "prepared" | "validated";
  createdAt: string;
  duplicate: boolean;
  framesDone: number;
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
    const existing = database.prepare("SELECT payload_json, status, created_at FROM episodes WHERE day_key = ?").get(dayKey);
    if (existing) {
      const plan = JSON.parse(String(existing.payload_json)) as KidsEpisodePlan;
      const files = saveEpisodeFiles(media, plan);
      return {
        plan,
        status: existing.status === "validated" ? "validated" : "prepared",
        createdAt: String(existing.created_at),
        duplicate: true,
        framesDone: completedFrameCount(files.frames, plan.frames).done,
      };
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
    return { plan, status: "prepared", createdAt, duplicate: false, framesDone: completedFrameCount(files.frames, plan.frames).done };
  } finally {
    database.close();
  }
}

export function readToday(now = new Date(), root = process.cwd()): StoredEpisode | null {
  const { db, media } = kidsLocations(root);
  const database = openKidsDb(db);
  try {
    const existing = database.prepare("SELECT payload_json, status, created_at FROM episodes WHERE day_key = ?").get(dayKeyFrom(now));
    if (!existing) return null;
    const plan = JSON.parse(String(existing.payload_json)) as KidsEpisodePlan;
    const files = saveEpisodeFiles(media, plan);
    return {
      plan,
      status: existing.status === "validated" ? "validated" : "prepared",
      createdAt: String(existing.created_at),
      duplicate: true,
      framesDone: completedFrameCount(files.frames, plan.frames).done,
    };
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

export function episodeView(stored: StoredEpisode | null, now = new Date()) {
  const stage = stored?.plan.stage ?? "preview";
  const spec = STAGE_SPEC[stage];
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
    mouth: "Benny's mouth follows the Piper narration when the voice timings are saved.",
    recovery: "Finished frames stay in the episode folder. A stopped render continues from the first missing frame, and a second render does not start while one is running.",
    render: stored
      ? `${stored.framesDone} of ${stored.plan.frames} frames are on disk. The laptop Blender job keeps them and does not upload.`
      : "Today's episode has not been prepared.",
  };
}

export function todayJob(now = new Date(), root = process.cwd()) {
  const stored = readToday(now, root);
  if (!stored) return null;
  return { episode: stored.plan, framesDone: stored.framesDone };
}
