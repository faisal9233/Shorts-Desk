import { execFileSync } from "child_process";
import { readFileSync } from "fs";
import { join } from "path";
import { describe, expect, it } from "vitest";

describe("Benny garden episode plan", () => {
  it("plans a 30 second 1920x1080 test and refuses a Short shape", () => {
    const raw = execFileSync("python3", ["-m", "shorts_worker.episode.plan"], {
      cwd: process.cwd(),
      env: { ...process.env, PYTHONPATH: join(process.cwd(), "python") },
      encoding: "utf8",
    });
    const plan = JSON.parse(raw);
    expect(plan.format).toBe("landscape");
    expect(plan.width).toBe(1920);
    expect(plan.height).toBe(1080);
    expect(plan.fps).toBe(24);
    expect(plan.seconds).toBe(30);
    expect(plan.frames).toBe(720);
    expect(plan.outputName).toBe("benny-garden-test.mp4");
    expect(plan.character.id).toBe("benny");
    expect(plan.character.colors.skin).toEqual([0.63, 0.7, 0.76, 1]);
    expect(plan.environment.id).toBe("garden");
    expect(plan.shots.map((shot: { action: string }) => shot.action)).toEqual(["idle", "walk", "wave", "look", "sit"]);
    expect(plan.rendered).toBe(false);
    expect(plan.requiresLaptop).toBe(true);
    expect(plan.audio).toBe("none");
    const scene = readFileSync(join(process.cwd(), "python/shorts_worker/episode/benny_scene.py"), "utf8");
    expect(scene).toContain("1920");
    expect(scene).toContain("1080");
    expect(scene).toContain("benny-garden-test.mp4");
    expect(scene).not.toContain("resolution_x = 1080");
    execFileSync("python3", ["-m", "py_compile", "python/shorts_worker/episode/plan.py", "python/shorts_worker/episode/benny_scene.py"], {
      cwd: process.cwd(),
    });
  });
});
