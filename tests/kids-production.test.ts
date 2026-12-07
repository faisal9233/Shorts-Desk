import { execFileSync } from "child_process";
import { mkdtempSync, readFileSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { describe, expect, it } from "vitest";
import { kidsRenderPlan } from "../src/lib/shorts/kids/local-render";
import { saveEpisodeFiles } from "../src/lib/shorts/kids/package";
import { composeEpisode } from "../src/lib/shorts/kids/compose";
import { KIDS_STAGES, nextStage } from "../src/lib/shorts/kids/library";

describe("kids production pipeline", () => {
  it("prepares 30-second, 3-minute, and 5-minute friend episodes and times Bunny's mouth", () => {
    const report = execFileSync("python3", ["-c", `
import json
from shorts_worker.kids.friends import friends_episode, validate_friends
from shorts_worker.kids.visemes import schedule, shape_for
plans = [friends_episode(seconds) for seconds in (30, 180, 300)]
for plan in plans:
    validate_friends(plan)
keys = schedule(["b", "ˈ", "ɛ", "n", "i"], 0.6, 1.8, 24)
print(json.dumps({
    "frames": [plan["frames"] for plan in plans],
    "upload": [plan["upload"] for plan in plans],
    "fiveStart": plans[2]["beats"][4]["start"],
    "shape": shape_for("ɛ"),
    "closed": shape_for("m"),
    "first": keys[0]["frame"],
    "last": keys[-1]["shape"],
    "rest": keys[-1]["frame"] > keys[0]["frame"],
    "unique": len(keys) == len({item["frame"] for item in keys}),
}))
`], { cwd: join(process.cwd(), "python"), encoding: "utf8" });
    const parsed = JSON.parse(report);
    expect(parsed.frames).toEqual([720, 4320, 7200]);
    expect(parsed.upload).toEqual([false, false, false]);
    expect(parsed.fiveStart).toBeGreaterThan(200);
    expect(parsed.shape).toBe("ee");
    expect(parsed.closed).toBe("closed");
    expect(parsed.first).toBe(15);
    expect(parsed.last).toBe("rest");
    expect(parsed.rest).toBe(true);
    expect(parsed.unique).toBe(true);
  });

  it("builds a 180-second picnic and refuses to call it complete without a picture and soundtrack", () => {
    const report = execFileSync("python3", ["-c", `
import json, tempfile
from pathlib import Path
from shorts_worker.kids.friends import chapter_story, validate_friends
from shorts_worker.kids.jobs import mark_complete
plan = chapter_story()
validate_friends(plan)
missing = False
try:
    mark_complete(Path(tempfile.mkdtemp()), frames=plan["frames"])
except RuntimeError as exc:
    missing = "MP4 is missing" in str(exc)
print(json.dumps({
    "seconds": plan["seconds"],
    "frames": plan["frames"],
    "title": plan["title"],
    "lines": len(plan["lines"]),
    "shots": len(plan["shots"]),
    "upload": plan["upload"],
    "chapter": plan["chapter"],
    "last": plan["lines"][-1]["start"],
    "missing": missing,
}))
`], { cwd: join(process.cwd(), "python"), encoding: "utf8" });
    const parsed = JSON.parse(report);
    expect(parsed.seconds).toBe(180);
    expect(parsed.frames).toBe(4320);
    expect(parsed.title).toBe("The Yellow Flower Picnic");
    expect(parsed.lines).toBe(12);
    expect(parsed.shots).toBeGreaterThanOrEqual(6);
    expect(parsed.upload).toBe(false);
    expect(parsed.chapter).toBe(true);
    expect(parsed.last).toBeGreaterThan(160);
    expect(parsed.missing).toBe(true);
    const script = readFileSync("python/shorts_worker/kids/render-episode.ps1", "utf8");
    expect(script).toContain("mark_complete");
    expect(script).toContain("was not marked complete");
  });

  it("turns a desk package into a friends render and refuses a second live render", () => {
    const report = execFileSync("python3", ["-c", `
import json, os, tempfile
from pathlib import Path
from shorts_worker.kids.friends import render_spec
from shorts_worker.kids.jobs import claim_render, release_render
desk = {"seconds": 30, "frames": 720, "title": "Pip's Garden Song", "scenes": [{"narration": "Pip practices a tiny song."}] * 5}
spec = render_spec(desk)
preview = render_spec({"seconds": 2, "frames": 48, "scenes": [{"narration": "Bunny wakes up."}]})
folder = Path(tempfile.mkdtemp())
(folder / "render.lock").write_text("999999", encoding="utf-8")
claim_render(folder)
release_render(folder)
(folder / "render.lock").write_text(str(os.getpid()), encoding="utf-8")
live = False
try:
    claim_render(folder)
except RuntimeError as exc:
    live = "already rendering" in str(exc)
try:
    render_spec({"seconds": 480, "frames": 11520})
    too_long = False
except RuntimeError:
    too_long = True
print(json.dumps({
    "title": spec["title"],
    "line": spec["lines"][0]["text"],
    "upload": spec["upload"],
    "preview": preview.get("previewFrames"),
    "live": live,
    "tooLong": too_long,
}))
`], { cwd: join(process.cwd(), "python"), encoding: "utf8" });
    const parsed = JSON.parse(report);
    expect(parsed.title).toBe("Pip's Garden Song");
    expect(parsed.line).toContain("Pip practices");
    expect(parsed.upload).toBe(false);
    expect(parsed.preview).toBe(48);
    expect(parsed.live).toBe(true);
    expect(parsed.tooLong).toBe(true);
    const daily = execFileSync("python3", ["-c", `
import json
from shorts_worker.kids.friends import render_spec
scenes = [
    {"narration": "Bunny finds a yellow feather.", "seconds": 50},
    {"narration": "He hops with it in his paws.", "seconds": 100},
    {"narration": "Pip flies down to see it.", "seconds": 50},
    {"narration": "Bunny looks at the feather.", "seconds": 50},
    {"narration": "The friends sit together.", "seconds": 50},
]
spec = render_spec({"seconds": 300, "frames": 7200, "title": "Bunny and the Yellow Feather", "scenes": scenes})
print(json.dumps({"title": spec["title"], "lines": [line["text"] for line in spec["lines"]], "upload": spec["upload"]}))
`], { cwd: join(process.cwd(), "python"), encoding: "utf8" });
    const story = JSON.parse(daily);
    expect(story.title).toBe("Bunny and the Yellow Feather");
    expect(story.lines).toEqual([
      "Bunny finds a yellow feather.",
      "He hops with it in his paws.",
      "Pip flies down to see it.",
      "Bunny looks at the feather.",
      "The friends sit together.",
    ]);
    expect(story.upload).toBe(false);
  });

  it("writes a laptop render package that cannot upload", () => {
    const root = mkdtempSync(join(tmpdir(), "kids-package-"));
    const saved = saveEpisodeFiles(root, composeEpisode("2026-12-06", "thirty"));
    const manifest = JSON.parse(readFileSync(saved.renderPath, "utf8"));
    expect(manifest.upload).toBe(false);
    expect(manifest.scene).toContain("friends_scene.py");
    expect(manifest.frames).toBe(720);
    expect(manifest.blender).toContain("Blender 5.3");
    const here = kidsRenderPlan("linux", saved.folder, false);
    const busy = kidsRenderPlan("win32", saved.folder, true);
    const ready = kidsRenderPlan("win32", saved.folder, false);
    expect(here.spawn).toBe(false);
    expect(here.message).toContain("was not started");
    expect(busy.spawn).toBe(false);
    expect(busy.busy).toBe(true);
    expect(busy.message).toContain("already rendering");
    expect(ready.spawn).toBe(true);
    expect(ready.args?.join(" ")).toContain("render-episode.ps1");
    expect(ready.args?.join(" ")).not.toContain("upload");
    expect(nextStage("chapter")).toBe("five");
    expect(KIDS_STAGES).toContain("five");
  });

  it("keeps the Windows render script compatible with PowerShell 5.1", () => {
    const script = readFileSync("python/shorts_worker/kids/render-episode.ps1", "utf8");
    expect(script).not.toContain("??");
    expect(script).not.toContain("utf8NoBOM");
    expect(script).toContain("Read-FrameBound");
    expect(script).toContain("Test-LiveLock");
    expect(script).toContain("already rendering");
    expect(script).toContain("already complete");
    expect(script).not.toContain("$Range[0]");
    const work = mkdtempSync(join(tmpdir(), "kids-lock-"));
    const runner = join(work, "lock.ps1");
    writeFileSync(runner, `
$ErrorActionPreference = 'Stop'
. '${join(process.cwd(), "python/shorts_worker/kids/render-episode.ps1")}'
Set-Content -LiteralPath '${join(work, "render.lock")}' -Value '999999' -Encoding ascii
if (Test-LiveLock '${join(work, "render.lock")}') { throw 'A dead lock was treated as live.' }
Write-Host 'STALE_LOCK_OK'
$bad = Join-Path '${work}' 'bad.ps1'
@'
$ErrorActionPreference = 'Stop'
. '${join(process.cwd(), "python/shorts_worker/kids/render-episode.ps1")}'
Read-FrameBound 1 'Start'
'@ | Set-Content -LiteralPath (Join-Path '${work}' 'bad.ps1') -Encoding ascii
`);
    const output = execFileSync("pwsh", ["-NoProfile", "-File", runner], { encoding: "utf8" });
    expect(output).toContain("STALE_LOCK_OK");
    const refused = join(work, "bad.ps1");
    writeFileSync(refused, `
$ErrorActionPreference = 'Stop'
. '${join(process.cwd(), "python/shorts_worker/kids/render-episode.ps1")}'
Read-FrameBound 1 'Start'
`);
    let message = "";
    try {
      execFileSync("pwsh", ["-NoProfile", "-File", refused], { encoding: "utf8" });
    } catch (error) {
      message = String((error as { stdout?: string; stderr?: string }).stdout || "") + String((error as { stderr?: string }).stderr || "");
    }
    expect(message).toContain("Blender was not started");
  });
});
