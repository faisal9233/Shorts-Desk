import { existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { composeStoryEpisode } from "../src/lib/shorts/kids/compose";
import { HINDI_VOICES, installHindiVoices, installKokoroHindi, KOKORO_FILES, KOKORO_REVISION } from "../src/lib/shorts/ensure-studio";
import { saveEpisodeFiles } from "../src/lib/shorts/kids/package";
import { readStudioResult, renderWindow } from "../src/lib/shorts/kids/produce";
import { episodeView, listHistory, queueDailyEpisode, recordKidsReport } from "../src/lib/shorts/kids/service";
import { generateStory, PILOT_STORY_ID, pilotStory, storyForDay } from "../src/lib/shorts/kids/stories";
import { estimateStorySeconds, MAX_EPISODE_SECONDS, MIN_EPISODE_SECONDS, validateStory } from "../src/lib/shorts/kids/story-types";

const previousDb = process.env.SHORTS_KIDS_DB;
const previousMedia = process.env.SHORTS_KIDS_MEDIA;
const DEVANAGARI = /[ऀ-ॿ]/;

afterEach(() => {
  if (previousDb === undefined) delete process.env.SHORTS_KIDS_DB;
  else process.env.SHORTS_KIDS_DB = previousDb;
  if (previousMedia === undefined) delete process.env.SHORTS_KIDS_MEDIA;
  else process.env.SHORTS_KIDS_MEDIA = previousMedia;
});

function useTemp() {
  const root = mkdtempSync(join(tmpdir(), "kids-studio-"));
  process.env.SHORTS_KIDS_DB = join(root, "kids-animation.sqlite");
  process.env.SHORTS_KIDS_MEDIA = join(root, "media");
  return root;
}

describe("Hindi stories", () => {
  it("has a complete Hindi pilot within 5 to 10 minutes", () => {
    const story = pilotStory();
    expect(story.id).toBe(PILOT_STORY_ID);
    expect(story.titleHi).toBe("नन्हा खरगोश और जादुई पेड़");
    expect(story.titleEn).toBe("The Little Rabbit and the Magical Tree");
    expect(validateStory(story)).toEqual([]);
    expect(story.scenes).toHaveLength(12);
    const seconds = estimateStorySeconds(story);
    expect(seconds).toBeGreaterThanOrEqual(MIN_EPISODE_SECONDS);
    expect(seconds).toBeLessThanOrEqual(MAX_EPISODE_SECONDS);
    for (const scene of story.scenes) for (const line of scene.lines) expect(line.text).toMatch(DEVANAGARI);
  });

  it("writes a new, valid story every day without repeats", () => {
    const used = new Set<string>([PILOT_STORY_ID]);
    for (let day = 1; day <= 30; day += 1) {
      const dayKey = `2027-01-${String(day).padStart(2, "0")}`;
      const story = generateStory(dayKey, used);
      expect(validateStory(story)).toEqual([]);
      expect(used.has(story.id)).toBe(false);
      const seconds = estimateStorySeconds(story);
      expect(seconds).toBeGreaterThanOrEqual(MIN_EPISODE_SECONDS);
      expect(seconds).toBeLessThanOrEqual(MAX_EPISODE_SECONDS);
      expect(story.language).toBe("hi");
      used.add(story.id);
    }
  });

  it("is deterministic for a day and leaves no template tokens", () => {
    const first = generateStory("2027-03-04", [PILOT_STORY_ID]);
    const again = generateStory("2027-03-04", [PILOT_STORY_ID]);
    expect(again).toEqual(first);
    const text = JSON.stringify(first);
    expect(text).not.toMatch(/\{[HS](:[mf]\|[mf])?\}/);
  });

  it("starts with the pilot, then moves to generated stories", () => {
    expect(storyForDay("2027-01-01").id).toBe(PILOT_STORY_ID);
    expect(storyForDay("2027-01-02", [PILOT_STORY_ID]).id).not.toBe(PILOT_STORY_ID);
  });
});

describe("story episodes on the desk", () => {
  it("composes a 1080p Hindi studio plan that never uploads", () => {
    const plan = composeStoryEpisode("2027-01-01", pilotStory());
    expect(plan.stage).toBe("story");
    expect(plan.engine).toBe("studio");
    expect(plan.language).toBe("hi");
    expect(plan.upload).toBe(false);
    expect([plan.width, plan.height, plan.fps]).toEqual([1920, 1080, 24]);
    expect(plan.frames).toBe(Math.round(plan.seconds * 24));
    expect(plan.narration).toMatch(DEVANAGARI);
  });

  it("saves a studio manifest and no placeholder music", () => {
    const root = useTemp();
    const plan = composeStoryEpisode("2027-01-01", pilotStory());
    const saved = saveEpisodeFiles(join(root, "media"), plan);
    const manifest = JSON.parse(readFileSync(saved.renderPath, "utf8"));
    expect(manifest.engine).toBe("studio");
    expect(manifest.upload).toBe(false);
    expect(manifest.pipeline).toBe("shorts_worker.kids.pipeline");
    expect(existsSync(saved.musicPath)).toBe(false);
    const episode = JSON.parse(readFileSync(saved.storyPath, "utf8"));
    expect(episode.story.titleHi).toBe("नन्हा खरगोश और जादुई पेड़");
  });

  it("shows each step of the run and keeps history", () => {
    const root = useTemp();
    const now = new Date("2027-01-01T02:00:00.000Z");
    const queued = queueDailyEpisode(now, root);
    let view = episodeView(queued, now, null, listHistory(14, root));
    expect(view.pipeline.find((item) => item.key === "story")?.status).toBe("done");
    expect(view.pipeline.find((item) => item.key === "narration")?.status).toBe("waiting");
    expect(view.history).toHaveLength(1);
    expect(view.titleHi).toBe("नन्हा खरगोश और जादुई पेड़");
    recordKidsReport({
      id: queued.plan.id,
      status: "rendering",
      framesDone: 1200,
      frames: 9745,
      message: "rendering",
      testedOnWindows: true,
      stages: { narration: { status: "done", detail: "piper Hindi, 406.0 s" }, render: { status: "running", detail: "1200/9745 frames" } },
      voice: { engine: "piper", license: "CC BY-NC-SA 4.0 (non-commercial)", commercialUse: false },
    }, root);
    const again = queueDailyEpisode(now, root);
    view = episodeView(again, now, null, listHistory(14, root));
    expect(view.frames).toBe(9745);
    expect(view.measuredLength).toBe(true);
    expect(view.pipeline.find((item) => item.key === "narration")?.status).toBe("done");
    expect(view.pipeline.find((item) => item.key === "render")?.detail).toContain("1200");
    expect(view.voice?.license).toContain("non-commercial");
  });
});

describe("laptop helpers", () => {
  it("waits for the optional render window in Malaysia time", () => {
    expect(renderWindow(new Date("2027-01-01T00:30:00.000Z"), "07-10").open).toBe(true); // 08:30 MYT
    expect(renderWindow(new Date("2027-01-01T04:00:00.000Z"), "07-10").open).toBe(false); // 12:00 MYT
    expect(renderWindow(new Date("2027-01-01T04:00:00.000Z"), undefined).open).toBe(true);
  });

  it("reads the studio status without claiming a finished episode", () => {
    const folder = mkdtempSync(join(tmpdir(), "kids-studio-result-"));
    mkdirSync(join(folder, "frames"));
    writeFileSync(join(folder, "timeline.json"), JSON.stringify({ frames: 48, fps: 24 }));
    writeFileSync(join(folder, "studio-status.json"), JSON.stringify({
      stages: { narration: { status: "done", detail: "ok" }, render: { status: "failed", detail: "Blender stopped" } },
      error: { stage: "render", message: "Blender stopped" },
      voice: { engine: "piper", license: "CC BY-NC-SA 4.0 (non-commercial)", commercialUse: false },
    }));
    writeFileSync(join(folder, "validation.json"), JSON.stringify({ ok: true, output: join(folder, "missing.mp4"), seconds: 2, frames: 48, quality: "final", checks: [] }));
    const result = readStudioResult(folder);
    expect(result.complete).toBe(false);
    expect(result.frames).toBe(48);
    expect(result.stages.render.status).toBe("failed");
    expect(result.error?.stage).toBe("render");
  });

  it("does not download the Hindi voices without permission", async () => {
    const root = mkdtempSync(join(tmpdir(), "kids-voices-"));
    const result = await installHindiVoices(root, false);
    expect(result.installed).toBe(false);
    expect(result.message).toContain("KIDS_HINDI_VOICE_DOWNLOAD=1");
    expect(result.message).toContain("non-commercial");
    expect(existsSync(join(root, "data", "voices"))).toBe(false);
    expect(HINDI_VOICES.every((voice) => voice.sha256.length === 64)).toBe(true);
  });
});

describe("Kokoro Hindi installer", () => {
  it("pins every file to a revision, size and checksum", () => {
    expect(KOKORO_REVISION).toMatch(/^[0-9a-f]{40}$/);
    expect(KOKORO_FILES.map((file) => file.name).sort()).toEqual(["hf_alpha.bin", "hf_beta.bin", "hm_omega.bin", "hm_psi.bin", "model_quantized.onnx"]);
    for (const file of KOKORO_FILES) {
      expect(file.sha256).toMatch(/^[0-9a-f]{64}$/);
      expect(file.bytes).toBeGreaterThan(0);
    }
    expect(KOKORO_FILES.reduce((sum, file) => sum + file.bytes, 0)).toBeLessThan(100_000_000);
  });

  it("downloads nothing until KIDS_KOKORO_DOWNLOAD=1 allows it", async () => {
    const root = mkdtempSync(join(tmpdir(), "kokoro-"));
    const result = await installKokoroHindi(root, false);
    expect(result.installed).toBe(false);
    expect(result.message).toContain("KIDS_KOKORO_DOWNLOAD=1");
    expect(result.message).toContain("Apache 2.0");
    expect(existsSync(join(root, "data", "voices", "kokoro"))).toBe(false);
  });
});
