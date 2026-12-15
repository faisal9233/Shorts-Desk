import { mkdtempSync, rmSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { writeMeta, writeScript } from "@/lib/studio/content";
import { openStudioDb, studioDbPath, type StudioDb } from "@/lib/studio/db";
import {
  applyWorkerUpdate,
  claimLaptopJob,
  counts,
  dayKey,
  listIssues,
  startToday,
  stepsOf,
  todaySnapshot,
  type StudioEnv,
} from "@/lib/studio/engine";
import { TOPICS } from "@/lib/studio/topics";

const ALL_ON: StudioEnv = { youtubeConnected: true, facebookConnected: true, workerOnline: true };
const ALL_OFF: StudioEnv = { youtubeConnected: false, facebookConnected: false, workerOnline: false };
const DAY1 = new Date("2026-12-13T06:00:00Z");
const DAY2 = new Date("2026-12-14T06:00:00Z");

let dir: string;
let db: StudioDb;

beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), "studio-"));
  process.env.SHORTS_STUDIO_DB = join(dir, "kids-studio.sqlite");
  db = openStudioDb();
});

afterEach(() => {
  db.close();
  delete process.env.SHORTS_STUDIO_DB;
  rmSync(dir, { recursive: true, force: true });
});

function finish(runId: string, env: StudioEnv, now: Date) {
  for (const agent of ["voice", "animation", "quality", "youtube", "facebook", "marketing"] as const) {
    const url = agent === "youtube" ? "https://youtu.be/x" : agent === "marketing" ? "https://www.youtube.com/shorts/s" : undefined;
    applyWorkerUpdate(db, env, { runId, agent, status: "done", message: `${agent} ok`, url }, now);
  }
}

describe("kids studio", () => {
  it("has 1000 unique topics", () => {
    expect(TOPICS).toHaveLength(1000);
    expect(new Set(TOPICS.map((topic) => topic.title.toLowerCase())).size).toBe(1000);
    expect(TOPICS.map((topic) => topic.no)).toEqual(TOPICS.map((_, index) => index + 1));
  });

  it("refuses the Shorts database and env files", () => {
    process.env.SHORTS_STUDIO_DB = "/x/shorts.sqlite";
    expect(() => studioDbPath()).toThrow();
    process.env.SHORTS_STUDIO_DB = "/x/.env";
    expect(() => studioDbPath()).toThrow();
  });

  it("writes an 8+ minute script and YouTube-safe metadata for every topic", () => {
    for (const topic of TOPICS) {
      const script = writeScript(topic);
      expect(script.minutes).toBeGreaterThanOrEqual(8);
      expect(script.quiz.length).toBeGreaterThanOrEqual(3);
      const meta = writeMeta(topic, script);
      expect(meta.title.length).toBeLessThanOrEqual(100);
      expect(meta.tags.join(",").length).toBeLessThanOrEqual(500);
      expect(meta.description.length).toBeLessThanOrEqual(5000);
    }
  });

  it("starts one video a day, topics in order", () => {
    const first = startToday(db, ALL_ON, DAY1);
    expect(first.run?.topicNo).toBe(1);
    const again = startToday(db, ALL_ON, DAY1);
    expect(again.duplicate).toBe(true);
    expect(again.run?.id).toBe(first.run?.id);
    const snap = todaySnapshot(db, DAY1);
    expect(snap.progress.percent).toBeGreaterThan(0);
    expect(snap.progress.percent).toBeLessThan(100);
    const second = startToday(db, ALL_ON, DAY2);
    expect(second.run?.topicNo).toBe(2);
  });

  it("goes from start to published, and pending drops to 0", () => {
    const { run } = startToday(db, ALL_ON, DAY1);
    expect(counts(db).pending).toBe(1);
    const job = claimLaptopJob(db, DAY1);
    expect(job?.runId).toBe(run!.id);
    expect(job?.meta?.title).toContain(TOPICS[0].title);
    expect(claimLaptopJob(db, DAY1)).toBeNull();
    finish(run!.id, ALL_ON, DAY1);
    const c = counts(db);
    expect(c).toMatchObject({ made: 1, published: 1, pending: 0, topicsDone: 1, topicsPending: 999 });
    const snap = todaySnapshot(db, DAY1);
    expect(snap.progress.percent).toBe(100);
    expect(snap.run?.report).toContain("Daily report for " + dayKey(DAY1));
    expect(stepsOf(db, run!.id).every((step) => step.status === "done")).toBe(true);
  });

  it("logs issues for missing connections and failed agents", () => {
    const { run } = startToday(db, ALL_OFF, DAY1);
    const titles = listIssues(db).map((issue) => issue.title);
    expect(titles).toEqual(expect.arrayContaining(["YouTube is not connected", "Facebook is not connected", "The laptop worker is offline"]));
    applyWorkerUpdate(db, ALL_OFF, { runId: run!.id, agent: "animation", status: "failed", message: "ffmpeg crashed" }, DAY1);
    expect(listIssues(db).some((issue) => issue.title === "Animation Agent failed" && issue.area === "videos")).toBe(true);
    startToday(db, ALL_ON, DAY2);
    const open = listIssues(db).map((issue) => issue.title);
    expect(open).not.toContain("YouTube is not connected");
    expect(open).toContain("Animation Agent failed");
  });

  it("blocks uploads when the video is made but platforms are not connected", () => {
    const { run } = startToday(db, ALL_OFF, DAY1);
    for (const agent of ["voice", "animation", "quality"] as const) applyWorkerUpdate(db, ALL_OFF, { runId: run!.id, agent, status: "done" }, DAY1);
    const steps = new Map(stepsOf(db, run!.id).map((step) => [step.agent, step.status]));
    expect(steps.get("youtube")).toBe("blocked");
    expect(counts(db)).toMatchObject({ made: 1, published: 0, pending: 1 });
  });
});
