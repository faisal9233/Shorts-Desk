import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import type { StudioDb } from "@/lib/studio/db";
import { KIDS_PROFILE, WHY_PROFILE, tickStudio } from "@/lib/studio/studio-runner";
import { WHY_TOPICS, whyEpisodeFor } from "@/lib/why/catalog";
import {
  applyWhyUpdate,
  approveRun,
  claimWhyJob,
  getWhyRun,
  mayPublish,
  openWhyDb,
  restoreWhyRun,
  setAutoPublish,
  startWhyToday,
  whyStepsOf,
  whyTodayView,
  type WhyEnv,
} from "@/lib/why/engine";
import { whyFacebookCaption, whyMeta, withPhotoCredits } from "@/lib/why/meta";

const ENV: WhyEnv = { youtubeConnected: true, facebookConnected: true, workerOnline: true };
const DAY1 = new Date("2026-12-23T06:00:00Z");
const DAY2 = new Date("2026-12-24T06:00:00Z");

let dir: string;
let db: StudioDb;

beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), "why-"));
  process.env.SHORTS_WHY_DB = join(dir, "why-studio.sqlite");
  db = openWhyDb();
});

afterEach(() => {
  db.close();
  delete process.env.SHORTS_WHY_DB;
  rmSync(dir, { recursive: true, force: true });
});

function step(runId: string, agent: string) {
  return whyStepsOf(db, runId).find((item) => item.agent === agent);
}

describe("Dunya Ki Sair topics and scripts", () => {
  it("has at least 3000 unique topics, numbered in order", () => {
    expect(WHY_TOPICS.length).toBeGreaterThanOrEqual(3000);
    expect(new Set(WHY_TOPICS.map((topic) => topic.title.toLowerCase())).size).toBe(WHY_TOPICS.length);
    expect(WHY_TOPICS.map((topic) => topic.no)).toEqual(WHY_TOPICS.map((_, index) => index + 1));
    expect(new Set(WHY_TOPICS.map((topic) => topic.category)).size).toBeGreaterThanOrEqual(30);
  });

  it("starts with Pakpattan, then Lahore: Urdu and Devanagari documentaries, line by line, with real sources", () => {
    expect(WHY_TOPICS[0].title).toBe("Pakpattan, Pakistan");
    expect(whyEpisodeFor(1)?.title_ur).toBe("پاکپتن کی سیر: صوفیوں کا شہر");
    expect(whyEpisodeFor(1)!.words).toBeGreaterThan(1000);
    expect(WHY_TOPICS[1].title).toBe("Lahore, Pakistan");
    expect(WHY_TOPICS.length).toBeGreaterThan(5000);
    expect(new Set(WHY_TOPICS.map((topic) => topic.title)).size).toBe(WHY_TOPICS.length);
    const episode = whyEpisodeFor(2)!;
    expect(episode.title_ur).toBe("لاہور کی سیر: ایک شہر، ہزار رنگ");
    expect(episode.style).toBe("documentary");
    expect(episode.words).toBeGreaterThan(1000);
    expect(episode.sources.length).toBeGreaterThanOrEqual(2);
    for (const source of episode.sources) expect(source.url).toMatch(/^https:\/\//);
    const lines = episode.chapters.flatMap((chapter) => chapter.scenes.flatMap((scene) => scene.lines));
    expect(lines.length).toBeGreaterThan(70);
    // Every picture is an AI clip made from a written prompt; each chapter names a music mood.
    expect(episode.ai).toBe(true);
    const shots = episode.chapters.flatMap((chapter) => chapter.scenes).filter((scene) => scene.visual.kind === "cine");
    expect(shots.length).toBeGreaterThan(60);
    for (const scene of shots) expect(JSON.parse(scene.visual.args[0])[0].prompt).toBeTruthy();
    for (const chapter of episode.chapters) expect(chapter.mood).toBeTruthy();
    // Karachi follows, and Pakistan comes before the rest of Asia, then the world.
    expect(whyEpisodeFor(3)?.place).toBe("Karachi, Pakistan");
    const firstAbroad = WHY_TOPICS.findIndex((topic) => topic.category !== "Pakistan");
    expect(WHY_TOPICS.slice(firstAbroad).findIndex((topic) => topic.category === "Pakistan")).toBe(-1);
    // Asia goes country by country, nearest first: Afghanistan, with Kabul (its capital) first.
    expect(WHY_TOPICS[firstAbroad].title).toBe("Kabul, Afghanistan");
    const countries = WHY_TOPICS.slice(firstAbroad, firstAbroad + 1745).map((topic) => topic.category);
    expect(countries.filter((c, i) => c !== countries[i - 1]).length).toBe(new Set(countries).size); // each country in one block
    for (const line of lines) {
      expect(line.ur).toMatch(/[\u0600-\u06ff]/);
      expect(line.hi).toMatch(/[\u0900-\u097f]/);
    }
  });

  it("writes an Urdu description with the sources, not marked for kids", () => {
    const meta = whyMeta(WHY_TOPICS[1], whyEpisodeFor(2)!);
    expect(meta.title.length).toBeLessThanOrEqual(100);
    expect(meta.description).toContain("ذرائع");
    expect(meta.description).toContain("https://whc.unesco.org/en/list/171");
    expect(meta.description).not.toMatch(/سائنس/);
    const credited = withPhotoCredits(meta, ["Badshahi Mosque.jpg: Someone, CC BY-SA 4.0, https://commons.wikimedia.org/wiki/File:Badshahi_Mosque.jpg"]);
    expect(credited.description).toContain("CC BY-SA 4.0");
    expect(withPhotoCredits(credited, ["Another.jpg: X, CC0, https://commons.wikimedia.org/wiki/File:Another.jpg"]).description).toBe(credited.description);
    expect(credited.description.length).toBeLessThanOrEqual(5000);
    expect(meta.description).not.toMatch(/made for kids|faisal/i);
    expect(meta.hashtags).toContain("#EverydayWhy");
    expect(meta.description).toContain("AI-generated");
    expect(meta.description).toContain("Facts checked): December 2026");
    expect(meta.tags).toContain("lahore history");
    const caption = whyFacebookCaption(meta, "https://www.youtube.com/watch?v=abc");
    expect(caption).toContain("https://www.youtube.com/watch?v=abc");
    expect(caption.split(meta.hashtags.join(" ")).length).toBe(2);
  });
});

describe("Dunya Ki Sair daily run", () => {
  it("makes one video a day from the next topic and hands the laptop the written script", () => {
    const started = startWhyToday(db, ENV, DAY1);
    expect(started.run?.topicNo).toBe(1);
    expect(startWhyToday(db, ENV, DAY1).duplicate).toBe(true);
    const job = claimWhyJob(db, DAY1)!;
    expect(job.episode.title_ur).toBe("پاکپتن کی سیر: صوفیوں کا شہر");
    expect(job.episode.name).toEqual({ ur: "پاکپتن", hi: "पाकपत्तन" });
    expect(job.next?.ur).toBeTruthy(); // the film ends with "next time we go to <next city>"
    expect(job.next?.hi).toMatch(/[\u0900-\u097F]/);
    expect(job.meta?.title).toBeTruthy();
    expect(claimWhyJob(db, DAY1)).toBeNull();
    // Every written topic follows in order, one a day; the first topic without a script starts nothing and says why.
    expect(startWhyToday(db, ENV, DAY2).run?.topicNo).toBe(2);
    let written = 0;
    while (whyEpisodeFor(WHY_TOPICS[written].no)) written++;
    expect(written).toBeGreaterThanOrEqual(4);
    for (let n = 3; n <= written + 1; n++) {
      const day = new Date(DAY1.getTime() + (n - 1) * 86_400_000);
      const next = startWhyToday(db, ENV, day);
      if (n <= written) expect(next.run?.topicNo).toBe(n);
      else {
        expect(next.run).toBeNull();
        expect(next.message).toMatch(/no written script/);
      }
    }
  });

  it("uploads by itself by default, and holds a video for the owner's OK when Publish by itself is off", () => {
    expect(whyTodayView(db, DAY1).autoPublish).toBe(true);
    expect(setAutoPublish(db, false).ok).toBe(true);
    const run = startWhyToday(db, ENV, DAY1).run!;
    claimWhyJob(db, DAY1);
    for (const agent of ["voice", "animation", "quality"] as const) applyWhyUpdate(db, ENV, { runId: run.id, agent, status: "done" }, DAY1);
    expect(getWhyRun(db, run.id)!.status).toBe("made");
    expect(step(run.id, "review")?.status).toBe("blocked");
    expect(step(run.id, "youtube")?.status).toBe("blocked");
    expect(mayPublish(db, getWhyRun(db, run.id)!)).toBe(false);
    expect(whyTodayView(db, DAY1).run?.approved).toBe(false);

    expect(approveRun(db, run.id, DAY1).ok).toBe(true);
    expect(mayPublish(db, getWhyRun(db, run.id)!)).toBe(true);
    expect(step(run.id, "review")?.status).toBe("done");
    expect(step(run.id, "youtube")?.status).toBe("waiting");
    expect(setAutoPublish(db, true).ok).toBe(true);
    expect(whyTodayView(db, DAY1).autoPublish).toBe(true);

    applyWhyUpdate(db, ENV, { runId: run.id, agent: "youtube", status: "done", url: "https://www.youtube.com/watch?v=abc" }, DAY1);
    applyWhyUpdate(db, ENV, { runId: run.id, agent: "facebook", status: "done", url: "https://www.facebook.com/1/videos/2" }, DAY1);
    expect(getWhyRun(db, run.id)!.status).toBe("published");
    expect(getWhyRun(db, run.id)!.output.youtubeUrl).toBe("https://www.youtube.com/watch?v=abc");
  });

  it("refuses to approve a video that is not finished", () => {
    const run = startWhyToday(db, ENV, DAY1).run!;
    expect(approveRun(db, run.id, DAY1).ok).toBe(false);
  });

  it("takes back a run the laptop kept after the desk lost its disk", () => {
    const run = startWhyToday(db, ENV, DAY1).run!;
    db.close();
    rmSync(process.env.SHORTS_WHY_DB!, { force: true });
    db = openWhyDb();
    // A run from the old science list (another title, or none) is not taken back as Lahore.
    expect(restoreWhyRun(db, { runId: run.id, day: run.dayKey, topicNo: 1, state: "made" as const, seconds: 700 }, DAY1)).toBe(false);
    expect(restoreWhyRun(db, { runId: run.id, day: run.dayKey, topicNo: 1, state: "made" as const, title: "آسمان نیلا کیوں ہے؟" }, DAY1)).toBe(false);
    const laptop = { runId: run.id, day: run.dayKey, topicNo: 1, state: "made" as const, title: "لاہور کی سیر: ایک شہر، ہزار رنگ", seconds: 700 };
    expect(restoreWhyRun(db, laptop, DAY1)).toBe(true);
    const back = getWhyRun(db, run.id)!;
    // Number 1 was Lahore's on the old list; the title finds Lahore's place now.
    expect(back.topicNo).toBe(2);
    expect(back.status).toBe("made");
    expect(back.output.approved).toBe(false);
    expect(step(run.id, "review")?.status).toBe("blocked");
    expect(restoreWhyRun(db, laptop, DAY1)).toBe(false);
  });

  it("keeps saved runs on the same city when Pakpattan moved every topic one place down", () => {
    const run = startWhyToday(db, ENV, DAY1).run!;
    db.prepare("UPDATE runs SET topic_no = 1").run();
    db.prepare("UPDATE topic_progress SET topic_no = 1").run();
    db.prepare("DELETE FROM settings WHERE key = 'topic_order'").run();
    db.close();
    db = openWhyDb();
    expect(getWhyRun(db, run.id)!.topicNo).toBe(2);
    db.close();
    db = openWhyDb();
    expect(getWhyRun(db, run.id)!.topicNo).toBe(2);
  });
});

describe("Dunya Ki Sair on the laptop", () => {
  it("asks its own desk routes and starts the Dunya Ki Sair renderer", async () => {
    const root = join(dir, "laptop");
    const calls: string[] = [];
    const fetchImpl = (async (url: string) => {
      calls.push(url);
      const answer = url.endsWith("/next") ? { ok: true, job: { runId: "why-1", day: "2026-12-23", topic: { no: 1 } }, missing: [] } : { ok: true };
      return new Response(JSON.stringify(answer), { status: 200 });
    }) as typeof fetch;
    const spawned: string[][] = [];
    await tickStudio({
      deskUrl: "https://desk.example",
      token: "worker-token-0123456789",
      root,
      fetchImpl,
      profile: WHY_PROFILE,
      waitFor: [KIDS_PROFILE],
      spawnRender: ({ command }) => {
        spawned.push(command);
        return 4242;
      },
      alive: () => false,
      env: { SHORTS_PYTHON: "python3" } as unknown as NodeJS.ProcessEnv,
    });
    expect(calls).toEqual(["https://desk.example/api/why/worker/next"]);
    expect(spawned[0]).toContain("shorts_worker.why_studio.run");
    expect(spawned[0].join(" ")).not.toContain("worker-token");
  });

  it("waits while the kids studio is rendering", async () => {
    const root = join(dir, "laptop");
    const kidsRun = join(root, "data", "studio", "kids-1");
    mkdirSync(kidsRun, { recursive: true });
    writeFileSync(join(kidsRun, "job.json"), JSON.stringify({ runId: "kids-1" }));
    writeFileSync(join(kidsRun, "started.json"), JSON.stringify({ pid: 99, at: 0, starts: 1 }));
    const bodies: Array<Record<string, unknown>> = [];
    const fetchImpl = (async (_url: string, init?: RequestInit) => {
      bodies.push(JSON.parse(String(init?.body || "{}")) as Record<string, unknown>);
      return new Response(JSON.stringify({ ok: true, job: null, missing: [] }), { status: 200 });
    }) as typeof fetch;
    const message = await tickStudio({
      deskUrl: "https://desk.example",
      token: "worker-token-0123456789",
      root,
      fetchImpl,
      profile: WHY_PROFILE,
      waitFor: [KIDS_PROFILE],
      spawnRender: () => {
        throw new Error("must not start");
      },
      alive: (pid) => pid === 99,
    });
    expect(bodies[0].busy).toBe(true);
    expect(message).toMatch(/waits while another studio renders/);
  });
});
