import { execFileSync } from "child_process";
import { mkdirSync, mkdtempSync, readFileSync, statSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { CHARACTERS } from "../src/lib/shorts/kids/library";
import { assembleCheckedEpisode, completedFrameCount, probeFile, writeMusicWav } from "../src/lib/shorts/kids/package";
import { advanceToday, prepareToday } from "../src/lib/shorts/kids/service";

const previousDb = process.env.SHORTS_KIDS_DB;
const previousMedia = process.env.SHORTS_KIDS_MEDIA;

afterEach(() => {
  if (previousDb === undefined) delete process.env.SHORTS_KIDS_DB;
  else process.env.SHORTS_KIDS_DB = previousDb;
  if (previousMedia === undefined) delete process.env.SHORTS_KIDS_MEDIA;
  else process.env.SHORTS_KIDS_MEDIA = previousMedia;
});

function useTemp() {
  const root = mkdtempSync(join(tmpdir(), "kids-episode-"));
  process.env.SHORTS_KIDS_DB = join(root, "kids-animation.sqlite");
  process.env.SHORTS_KIDS_MEDIA = join(root, "media");
  return root;
}

describe("kids episode desk", () => {
  it("prepares one garden episode a day and keeps Bunny's colors", () => {
    const root = useTemp();
    const now = new Date("2026-12-04T02:00:00.000Z");
    const first = prepareToday(now, root);
    const again = prepareToday(now, root);
    expect(first.duplicate).toBe(false);
    expect(again.duplicate).toBe(true);
    expect(again.plan.id).toBe(first.plan.id);
    expect(first.plan.upload).toBe(false);
    expect(first.plan.characters[0]).toEqual(CHARACTERS.bunny);
    expect(first.plan.characters.map((character) => character.name)).toEqual(["Bunny", "Pip", "Momo", "Lulu"]);
    expect(first.plan.stage).toBe("preview");
    expect(first.plan.frames).toBe(48);
    expect(first.plan.scenes[0].narration.length).toBeGreaterThan(10);
    const music = join(root, "media", first.plan.id, "music.wav");
    const before = statSync(music).mtimeMs;
    writeMusicWav(music, 2);
    expect(statSync(music).mtimeMs).toBe(before);
    const probed = probeFile(music);
    expect(Number(probed.format?.duration)).toBeGreaterThan(1.9);
    expect(probed.streams?.[0]?.codec_type).toBe("audio");
  });

  it("refuses the Shorts database and will not replace a finished frame", () => {
    const root = useTemp();
    const db = join(root, "shorts.sqlite");
    writeFileSync(db, "keep-the-shorts-database");
    process.env.SHORTS_KIDS_DB = db;
    expect(() => prepareToday(new Date("2026-12-04T02:00:00.000Z"), root)).toThrow(/Shorts database/);
    expect(readFileSync(db, "utf8")).toBe("keep-the-shorts-database");
    process.env.SHORTS_KIDS_DB = join(root, "kids-animation.sqlite");
    const prepared = prepareToday(new Date("2026-12-04T02:00:00.000Z"), root);
    const frame = join(root, "media", prepared.plan.id, "frames", "frame_0001.png");
    writeFileSync(frame, Buffer.alloc(2048, 7));
    const count = completedFrameCount(join(root, "media", prepared.plan.id, "frames"), 48);
    expect(count.done).toBe(1);
    expect(count.missing[0]).toBe(2);
    expect(readFileSync(frame).length).toBe(2048);
  });

  it("moves to the 30-second test only after the preview picture checks", () => {
    const root = useTemp();
    const now = new Date("2026-12-05T02:00:00.000Z");
    prepareToday(now, root);
    const probe = {
      streams: [{ codec_type: "video", width: 1920, height: 1080, avg_frame_rate: "24/1", duration: "2" }],
      format: { duration: "2" },
    };
    const moved = advanceToday(probe, now, root);
    expect(moved.advanced).toBe(true);
    expect(moved.plan.stage).toBe("thirty");
    expect(moved.plan.frames).toBe(720);
    expect(moved.plan.validatedStages).toEqual(["preview"]);
    const silentThirty = {
      streams: [{ codec_type: "video", width: 1920, height: 1080, avg_frame_rate: "24/1", duration: "30" }],
      format: { duration: "30" },
    };
    expect(() => advanceToday(silentThirty, now, root)).toThrow(/music track/);
  });

  it("assembles a checked episode without rewriting finished frames", () => {
    const root = useTemp();
    const frames = join(root, "frames");
    mkdirSync(frames);
    execFileSync("ffmpeg", ["-y", "-f", "lavfi", "-i", "color=c=0x6688aa:s=1920x1080:r=24", "-frames:v", "48", join(frames, "frame_%04d.png")], { stdio: "pipe" });
    const music = join(root, "music.wav");
    writeMusicWav(music, 2);
    const output = join(root, "episode.mp4");
    const size = statSync(join(frames, "frame_0001.png")).size;
    const checked = assembleCheckedEpisode({ framesDir: frames, musicPath: music, output, frames: 48 });
    expect(checked.audioStreams).toBe(1);
    expect(checked.width).toBe(1920);
    expect(statSync(join(frames, "frame_0001.png")).size).toBe(size);
    expect(() => assembleCheckedEpisode({ framesDir: join(root, "empty"), musicPath: music, output: join(root, "nope.mp4"), frames: 48 })).toThrow(/still missing/);
  });

  it("keeps the garden render script compatible with Windows PowerShell 5.1", () => {
    const script = readFileSync("python/shorts_worker/kids/run-garden-test.ps1", "utf8");
    expect(script).toContain("[PSCustomObject]@{ Start = $start; End = $end }");
    expect(script).toContain("return ,$ranges.ToArray()");
    expect(script).toContain("Read-FrameBound");
    expect(script).toContain("Refusing split frame number");
    expect(script).not.toContain("$Range[0]");
    expect(script).not.toContain("??");
    expect(script).not.toContain("utf8NoBOM");
  });
});
