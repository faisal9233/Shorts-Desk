import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { openStudioDb, type StudioDb } from "@/lib/studio/db";
import { getRun, laptopNext, listRuns, restoreLaptopRun, startToday, stepsOf, topicStatus, type StudioEnv } from "@/lib/studio/engine";
import { KIDS_PROFILE, publishFinal, STUDIO_RESET_ID, studioPython, studioResetDone, tickStudio, WHY_PROFILE, WHY_RESET_ID } from "@/lib/studio/studio-runner";

const ENV: StudioEnv = { youtubeConnected: true, facebookConnected: true, workerOnline: true };
const DAY1 = new Date("2026-12-13T06:00:00Z");
const DAY2 = new Date("2026-12-14T06:00:00Z");
const TOKEN = "worker-token-0123456789";

let dir: string;
let db: StudioDb;

beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), "studio-runner-"));
  process.env.SHORTS_STUDIO_DB = join(dir, "kids-studio.sqlite");
  db = openStudioDb();
});

afterEach(() => {
  db.close();
  delete process.env.SHORTS_STUDIO_DB;
  rmSync(dir, { recursive: true, force: true });
});

describe("desk side", () => {
  it("starts nothing by itself; the laptop gets only the video the owner started", () => {
    expect(laptopNext(db, ENV, { busy: false, runs: [] }, DAY1).job).toBeNull();
    expect(listRuns(db)).toHaveLength(0);
    startToday(db, ENV, DAY1);
    expect(laptopNext(db, ENV, { busy: true, runs: [] }, DAY1).job).toBeNull();
    const first = laptopNext(db, ENV, { busy: false, runs: [] }, DAY1);
    expect(first.job?.day).toBe("2026-12-13");
    expect(laptopNext(db, ENV, { busy: false, runs: [] }, DAY1).job).toBeNull();
    expect(laptopNext(db, ENV, { busy: false, runs: [] }, DAY2).job).toBeNull();
    expect(listRuns(db)).toHaveLength(1);
  });

  it("takes back a run the laptop kept after the desk lost its disk", () => {
    const run = startToday(db, ENV, DAY1).run!;
    const job = { runId: run.id, day: run.dayKey, topic: { no: run.topicNo }, script: run.output.script, meta: run.output.meta };
    // A fresh database, as after a Render restart.
    db.close();
    rmSync(process.env.SHORTS_STUDIO_DB!, { force: true });
    db = openStudioDb();
    const laptop = { runId: run.id, day: run.dayKey, topicNo: run.topicNo, state: "made" as const, seconds: 501 };
    const asked = laptopNext(db, ENV, { busy: false, runs: [laptop] }, DAY1);
    expect(asked).toEqual({ job: null, missing: [run.id] });
    expect(restoreLaptopRun(db, ENV, job, laptop, DAY1)).toBe(true);
    const back = getRun(db, run.id)!;
    expect(back.status).toBe("made");
    expect(stepsOf(db, run.id).find((step) => step.agent === "youtube")?.status).toBe("waiting");
    expect(topicStatus(db).get(run.topicNo)?.status).toBe("in_progress");
    // Today already has its run, so no second video starts.
    expect(laptopNext(db, ENV, { busy: false, runs: [laptop] }, DAY1)).toEqual({ job: null, missing: [] });
    expect(restoreLaptopRun(db, ENV, job, laptop, DAY1)).toBe(false);
  });
});

describe("laptop side", () => {
  function fakeDesk(answers: Array<Record<string, unknown>>) {
    const calls: Array<{ url: string; body: Record<string, unknown> | null }> = [];
    const fetchImpl = (async (url: string, init?: RequestInit) => {
      const body = init?.body ? (JSON.parse(String(init.body)) as Record<string, unknown>) : null;
      calls.push({ url, body });
      const answer = url.endsWith("/next") ? answers.shift() || { ok: true, job: null, missing: [] } : { ok: true };
      return new Response(JSON.stringify(answer), { status: 200 });
    }) as typeof fetch;
    return { calls, fetchImpl };
  }

  it("starts one Python render for a new job and keeps the token out of the command", async () => {
    const root = join(dir, "laptop");
    const desk = fakeDesk([{ ok: true, job: { runId: "run-1", day: "2026-12-13", topic: { no: 7 } }, missing: [] }]);
    const spawned: Array<{ command: string[]; env: NodeJS.ProcessEnv; cwd: string }> = [];
    const message = await tickStudio({
      deskUrl: "https://desk.example/",
      token: TOKEN,
      root,
      fetchImpl: desk.fetchImpl,
      spawnRender: (input) => (spawned.push(input), 4242),
      alive: () => true,
      env: { SHORTS_PYTHON: "py -3" } as unknown as NodeJS.ProcessEnv,
    });
    expect(message).toContain("started today's video");
    expect(spawned).toHaveLength(1);
    expect(spawned[0].command.slice(0, 4)).toEqual(["py", "-3", "-m", "shorts_worker.kids_studio.run"]);
    expect(spawned[0].command.join(" ")).not.toContain(TOKEN);
    expect(spawned[0].env.WORKER_TOKEN).toBe(TOKEN);
    expect(spawned[0].cwd).toBe(join(root, "python"));
    expect(JSON.parse(readFileSync(join(root, "data", "studio", "run-1", "started.json"), "utf8")).pid).toBe(4242);

    // Next poll: the render is still running, so the laptop says busy and starts nothing.
    await tickStudio({ deskUrl: "https://desk.example", token: TOKEN, root, fetchImpl: desk.fetchImpl, spawnRender: () => 1, alive: () => true });
    const second = desk.calls.at(-1)!;
    expect(second.body?.busy).toBe(true);
    expect(second.body?.runs).toEqual([{ runId: "run-1", day: "2026-12-13", topicNo: 7, state: "rendering" }]);
  });

  it("pauses an Dunya Ki Sair render when the kids video is due, and the paused render resumes without counting as a failure", async () => {
    const root = join(dir, "laptop");
    const whyRun = join(root, "data", "why-studio", "why-1");
    mkdirSync(whyRun, { recursive: true });
    writeFileSync(join(root, "data", "why-studio-reset.json"), JSON.stringify({ id: WHY_RESET_ID }));
    writeFileSync(join(whyRun, "job.json"), JSON.stringify({ runId: "why-1", day: "2026-12-13", topic: { no: 2 } }));
    writeFileSync(join(whyRun, "started.json"), JSON.stringify({ pid: 777, at: 1, starts: 1 }));
    const running = new Set([777]);
    const stopped: number[] = [];
    const desk = fakeDesk([{ ok: true, job: { runId: "kids-1", day: "2026-12-13", topic: { no: 7 } }, missing: [] }]);
    const message = await tickStudio({
      deskUrl: "https://desk.example",
      token: TOKEN,
      root,
      fetchImpl: desk.fetchImpl,
      spawnRender: () => (running.add(4242), 4242),
      alive: (pid) => running.has(pid),
      stop: (pid) => (stopped.push(pid), running.delete(pid)),
      profile: KIDS_PROFILE,
      waitFor: [WHY_PROFILE],
      preempt: [WHY_PROFILE],
    });
    expect(desk.calls[0].body?.busy).toBe(false);
    expect(stopped).toEqual([777]);
    expect(message).toContain("Dunya Ki Sair: paused");
    expect(message).toContain("started today's video");
    expect(JSON.parse(readFileSync(join(whyRun, "started.json"), "utf8")).paused).toBe(true);

    // While the kids video renders, Dunya Ki Sair waits; once it is done, the paused run starts again with the same count.
    const why = fakeDesk([{ ok: true, job: null, missing: [] }, { ok: true, job: null, missing: [] }]);
    const waiting = await tickStudio({ deskUrl: "https://desk.example", token: TOKEN, root, fetchImpl: why.fetchImpl, spawnRender: () => 1, alive: (pid) => running.has(pid), profile: WHY_PROFILE, waitFor: [KIDS_PROFILE] });
    expect(waiting).toContain("waits while another studio renders");
    running.delete(4242);
    writeFileSync(join(root, "data", "studio", "kids-1", "status.json"), JSON.stringify({ state: "failed", at: Date.now() / 1000 }));
    const resumed = await tickStudio({ deskUrl: "https://desk.example", token: TOKEN, root, fetchImpl: why.fetchImpl, spawnRender: () => 888, alive: (pid) => running.has(pid), profile: WHY_PROFILE, waitFor: [KIDS_PROFILE] });
    expect(resumed).toContain("why-1: restarted");
    const started = JSON.parse(readFileSync(join(whyRun, "started.json"), "utf8"));
    expect(started.pid).toBe(888);
    expect(started.starts).toBe(1);
  });

  it("starts Dunya Ki Sair fresh once: the old test videos are deleted and never handed back to the desk", async () => {
    const root = join(dir, "why-fresh");
    const old = join(root, "data", "why-studio", "lahore-test");
    mkdirSync(old, { recursive: true });
    writeFileSync(join(old, "job.json"), JSON.stringify({ runId: "lahore-test", day: "2026-12-20", topic: { no: 2 } }));
    writeFileSync(join(old, "status.json"), JSON.stringify({ state: "done", at: 1 }));
    writeFileSync(join(old, "video.mp4"), "old");
    const kids = join(root, "data", "studio", "kids-keep");
    mkdirSync(kids, { recursive: true });
    writeFileSync(join(root, "data", "studio-reset.json"), JSON.stringify({ id: STUDIO_RESET_ID }));
    const desk = fakeDesk([{ ok: true, job: null, missing: [] }]);
    const message = await tickStudio({ deskUrl: "https://desk.example", token: TOKEN, root, fetchImpl: desk.fetchImpl, spawnRender: () => 1, alive: () => false, profile: WHY_PROFILE });
    expect(message).toContain("Dunya Ki Sair: started fresh; removed 1 old run(s)");
    expect(existsSync(old)).toBe(false);
    expect(existsSync(kids)).toBe(true); // the kids studio is never touched
    expect(studioResetDone(root, WHY_PROFILE)).toBe(true);
    expect(desk.calls.at(-1)!.body).toMatchObject({ resetAck: WHY_RESET_ID, runs: [] });
  });

  it("restarts a render the laptop lost, gives the desk back forgotten runs, and uploads a finished video", async () => {
    const root = join(dir, "laptop");
    const runDir = join(root, "data", "studio", "run-2");
    mkdirSync(runDir, { recursive: true });
    writeFileSync(join(root, "data", "studio-reset.json"), JSON.stringify({ id: STUDIO_RESET_ID }));
    writeFileSync(join(runDir, "job.json"), JSON.stringify({ runId: "run-2", day: "2026-12-13", topic: { no: 9 }, script: {}, meta: {} }));
    writeFileSync(join(runDir, "started.json"), JSON.stringify({ pid: 99, at: 0, starts: 1 }));
    let started = 0;
    const desk = fakeDesk([{ ok: true, job: null, missing: ["run-2"] }, { ok: true, job: null, missing: [], restored: 1 }]);
    const message = await tickStudio({ deskUrl: "https://desk.example", token: TOKEN, root, fetchImpl: desk.fetchImpl, spawnRender: () => (started += 1, 7), alive: () => false });
    expect(started).toBe(1);
    expect(message).toContain("restarted");
    expect(message).toContain("gave the desk back 1");
    expect((desk.calls[1].body?.restore as Array<{ runId: string }>)[0].runId).toBe("run-2");

    // The render finishes: the next poll uploads once, and not again within ten minutes.
    writeFileSync(join(runDir, "video.mp4"), "video");
    writeFileSync(join(runDir, "status.json"), JSON.stringify({ state: "done", video: join(runDir, "video.mp4"), seconds: 500 }));
    const published: string[] = [];
    const publish = (async (input: { runId: string }) => {
      published.push(input.runId);
      return [
        { platform: "youtube", ok: true, message: "Uploaded.", url: "https://www.youtube.com/watch?v=abc" },
        { platform: "facebook", ok: false, message: "Uploads are locked." },
      ];
    }) as unknown as Parameters<typeof tickStudio>[0]["publish"];
    await tickStudio({ deskUrl: "https://desk.example", token: TOKEN, root, fetchImpl: desk.fetchImpl, publish, now: 1_000_000 });
    await tickStudio({ deskUrl: "https://desk.example", token: TOKEN, root, fetchImpl: desk.fetchImpl, publish, now: 1_000_000 + 60_000 });
    expect(published).toEqual(["run-2"]);
    const report = desk.calls.at(-1)!.body!.runs as Array<Record<string, unknown>>;
    expect(report[0]).toMatchObject({ state: "made", youtubeUrl: "https://www.youtube.com/watch?v=abc", seconds: 500 });
    await tickStudio({ deskUrl: "https://desk.example", token: TOKEN, root, fetchImpl: desk.fetchImpl, publish, now: 1_000_000 + 11 * 60_000 });
    expect(published).toEqual(["run-2", "run-2"]);
    expect(existsSync(join(runDir, "published.json"))).toBe(true);
  });

  it("throws away old runs once for a fresh start, and the desk ignores a laptop that has not", async () => {
    const root = join(dir, "laptop");
    const old = join(root, "data", "studio", "old-run");
    mkdirSync(old, { recursive: true });
    writeFileSync(join(old, "job.json"), JSON.stringify({ runId: "old-run", day: "2026-12-12", topic: { no: 1 } }));
    writeFileSync(join(old, "status.json"), JSON.stringify({ state: "done", video: join(old, "video.mp4") }));
    const desk = fakeDesk([]);
    const message = await tickStudio({ deskUrl: "https://desk.example", token: TOKEN, root, fetchImpl: desk.fetchImpl, alive: () => false });
    expect(message).toContain("removed 1 old run");
    expect(existsSync(old)).toBe(false);
    expect(studioResetDone(root)).toBe(true);
    expect(desk.calls.at(-1)!.body).toMatchObject({ resetAck: STUDIO_RESET_ID, runs: [] });
    const again = await tickStudio({ deskUrl: "https://desk.example", token: TOKEN, root, fetchImpl: desk.fetchImpl, alive: () => false });
    expect(again).not.toContain("removed");
  });

  it("tries a failed render again after two minutes, up to three starts", async () => {
    const root = join(dir, "laptop");
    const runDir = join(root, "data", "studio", "run-3");
    mkdirSync(runDir, { recursive: true });
    writeFileSync(join(root, "data", "studio-reset.json"), JSON.stringify({ id: STUDIO_RESET_ID }));
    writeFileSync(join(runDir, "job.json"), JSON.stringify({ runId: "run-3", day: "2026-12-15", topic: { no: 1 } }));
    writeFileSync(join(runDir, "started.json"), JSON.stringify({ pid: 5, at: 0, starts: 1 }));
    writeFileSync(join(runDir, "status.json"), JSON.stringify({ state: "failed", at: 1000, reason: "ModuleNotFoundError: No module named 'cv2'" }));
    let started = 0;
    const desk = fakeDesk([]);
    const tick = (now: number) => tickStudio({ deskUrl: "https://desk.example", token: TOKEN, root, fetchImpl: desk.fetchImpl, spawnRender: () => (started += 1, 9), alive: () => false, now });
    await tick(1000 * 1000 + 60_000);
    expect(started).toBe(0);
    await tick(1000 * 1000 + 3 * 60_000);
    expect(started).toBe(1);
    expect(existsSync(join(runDir, "status.json"))).toBe(false);
    writeFileSync(join(runDir, "status.json"), JSON.stringify({ state: "failed", at: 2000, reason: "again" }));
    writeFileSync(join(runDir, "started.json"), JSON.stringify({ pid: 5, at: 0, starts: 3 }));
    await tick(2000 * 1000 + 10 * 60_000);
    expect(started).toBe(1);
  });

  it("counts an upload the platform already has as finished", () => {
    expect(publishFinal([{ platform: "youtube", ok: false, message: "This video is already uploaded there." }, { platform: "facebook", ok: true, message: "Posted." }])).toBe(true);
    expect(publishFinal([{ platform: "youtube", ok: false, message: "Uploads are locked." }])).toBe(false);
  });

  it("picks Python the way Windows has it", () => {
    expect(studioPython({} as unknown as NodeJS.ProcessEnv, "win32")).toEqual(["py", "-3"]);
    expect(studioPython({} as unknown as NodeJS.ProcessEnv, "linux")).toEqual(["python3"]);
    expect(studioPython({ SHORTS_PYTHON: "C:\\Python312\\python.exe" } as unknown as NodeJS.ProcessEnv, "win32")).toEqual(["C:\\Python312\\python.exe"]);
  });
});

describe("upload lock survives a Render restart", () => {
  it("brings ARM UPLOADS back from the laptop copy, and a newer choice wins", async () => {
    const { deskArm, restoreArm, setArm, readArmBackup, writeArmBackup } = await import("@/lib/studio/arm-backup");
    const settings = new Map<string, string>();
    const store = { setting: (key: string) => settings.get(key) ?? null, setSetting: (key: string, value: string) => void settings.set(key, value) };
    setArm(store, true, new Date("2026-12-13T05:00:00Z"));
    const root = join(dir, "laptop");
    writeArmBackup(root, readArmBackup(root), deskArm(store));
    expect(readArmBackup(root)).toEqual({ armed: true, at: "2026-12-13T05:00:00.000Z" });

    settings.clear(); // Render restarted: the desk forgot.
    expect(restoreArm(store, readArmBackup(root))).toBe(true);
    expect(store.setting("upload_armed")).toBe("true");

    setArm(store, false, new Date("2026-12-13T06:00:00Z")); // The owner locks it later.
    expect(restoreArm(store, readArmBackup(root))).toBe(false);
    expect(store.setting("upload_armed")).toBe("false");
  });
});

describe("written lessons", () => {
  it("has a full A to Z lesson for topic 1 and a lesson for every topic", async () => {
    const { lessonFor } = await import("@/lib/studio/lessons");
    const abc = lessonFor(1)!;
    expect(abc.items.map((item) => item.card[0]).join("")).toBe("ABCDEFGHIJKLMNOPQRSTUVWXYZ");
    for (let no = 1; no <= 1000; no += 1) {
      const lesson = lessonFor(no)!;
      expect(lesson.items.length).toBeGreaterThan(3);
      for (const q of lesson.quiz) expect(q.choices).toContain(q.answer);
    }
    expect(lessonFor(1001)).toBeNull();
  });
});
