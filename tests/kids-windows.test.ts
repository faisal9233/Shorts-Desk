import { execFileSync } from "child_process";
import { mkdtempSync, readFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { produceKidsOnWorker } from "../src/lib/shorts/kids/produce";
import { ensureTodayEpisode, kidsDeskStatus, queueDailyEpisode, recordKidsReport, saveHostCheck, todayJob } from "../src/lib/shorts/kids/service";
import { diagnoseKidsHost, parseWindowsDiagnostic, untouchedWindowsDiagnostic } from "../src/lib/shorts/kids/windows-diagnostic";

const previousDb = process.env.SHORTS_KIDS_DB;
const previousMedia = process.env.SHORTS_KIDS_MEDIA;

afterEach(() => {
  if (previousDb === undefined) delete process.env.SHORTS_KIDS_DB;
  else process.env.SHORTS_KIDS_DB = previousDb;
  if (previousMedia === undefined) delete process.env.SHORTS_KIDS_MEDIA;
  else process.env.SHORTS_KIDS_MEDIA = previousMedia;
});

function useTemp() {
  const root = mkdtempSync(join(tmpdir(), "kids-windows-"));
  process.env.SHORTS_KIDS_DB = join(root, "kids-animation.sqlite");
  process.env.SHORTS_KIDS_MEDIA = join(root, "media");
  return root;
}

describe("kids windows diagnostics", () => {
  it("does not call Windows or report a pass on this machine", () => {
    let called = false;
    const report = diagnoseKidsHost({
      platform: "linux",
      runWindows: () => {
        called = true;
        return { ok: true, stdout: "{\"testedOnWindows\":true,\"readyToRender\":true,\"checks\":[]}" };
      },
    });
    expect(called).toBe(false);
    expect(report.testedOnWindows).toBe(false);
    expect(report.readyToRender).toBe(false);
    expect(report.checks.every((check) => check.status === "not_tested")).toBe(true);
    expect(untouchedWindowsDiagnostic().readyToRender).toBe(false);
    const failedWindows = diagnoseKidsHost({
      platform: "win32",
      runWindows: () => ({ ok: false, stdout: "" }),
    });
    expect(failedWindows.testedOnWindows).toBe(true);
    expect(failedWindows.readyToRender).toBe(false);
    expect(failedWindows.checks.find((check) => check.name === "powershell")?.status).toBe("fail");
  });

  it("trusts a Windows report only when the required checks passed", () => {
    const checks = ["blender", "ffmpeg", "ffprobe", "python", "dependencies", "piper", "storage", "write", "powershell", "renderDirectory", "worker"].map((name) => ({
      name,
      status: "pass",
      detail: `${name} was checked.`,
    }));
    const passed = parseWindowsDiagnostic(JSON.stringify({ testedOnWindows: true, readyToRender: true, checks }));
    expect(passed.testedOnWindows).toBe(true);
    expect(passed.readyToRender).toBe(true);
    const failed = parseWindowsDiagnostic(JSON.stringify({
      testedOnWindows: true,
      readyToRender: true,
      checks: checks.map((check) => check.name === "blender" ? { ...check, status: "fail", detail: "Blender 5.3 was not found." } : check),
    }));
    expect(failed.readyToRender).toBe(false);
    expect(parseWindowsDiagnostic("not json").testedOnWindows).toBe(false);
  });

  it("queues one Hindi story episode and refuses a completion that was not checked", () => {
    const root = useTemp();
    const now = new Date("2026-12-08T02:00:00.000Z");
    const first = queueDailyEpisode(now, root);
    const again = queueDailyEpisode(now, root);
    expect(first.duplicate).toBe(false);
    expect(first.status).toBe("queued");
    expect(first.plan.stage).toBe("story");
    expect(first.plan.story?.id).toBe("little-rabbit-magical-tree");
    expect(first.plan.titleHi).toBe("नन्हा खरगोश और जादुई पेड़");
    expect(first.plan.seconds).toBeGreaterThanOrEqual(300);
    expect(first.plan.seconds).toBeLessThanOrEqual(600);
    expect(first.plan.upload).toBe(false);
    expect(first.plan.characters.map((character) => character.name)).toEqual(["Bunny", "Pip", "Momo", "Lulu"]);
    expect(again.duplicate).toBe(true);
    expect(todayJob(now, root)?.episode.id).toBe(first.plan.id);
    const frames = 9745;
    const seconds = frames / 24;
    const note = recordKidsReport({
      id: first.plan.id,
      status: "complete",
      framesDone: frames,
      frames,
      message: "done",
      testedOnWindows: false,
      pictureSeconds: seconds,
      audioSeconds: seconds,
      validationOk: true,
      quality: "final",
    }, root);
    expect(note.accepted).toBe(false);
    expect(todayJob(now, root)?.status).toBe("queued");
    const noted = recordKidsReport({
      id: first.plan.id,
      status: "noted",
      framesDone: 0,
      message: "The Windows tools passed. Blender was not started because a Shorts job is already in progress.",
      testedOnWindows: true,
      workerCommit: "b92a00d2cf1703e35f30ee0e93bd2d539f5e6a96",
    }, root);
    expect(noted.accepted).toBe(true);
    expect(todayJob(now, root)?.status).toBe("queued");
    const unchecked = recordKidsReport({
      id: first.plan.id,
      status: "complete",
      framesDone: frames,
      frames,
      message: "draft only",
      testedOnWindows: true,
      pictureSeconds: seconds,
      audioSeconds: seconds,
      validationOk: true,
      quality: "draft",
    }, root);
    expect(unchecked.accepted).toBe(false);
    expect(unchecked.message).toContain("final-quality");
    expect(todayJob(now, root)).toBeNull();
    const retry = queueDailyEpisode(now, root);
    expect(retry.status).toBe("queued");
    expect(retry.plan.story?.id).toBe(first.plan.story?.id);
    const short = recordKidsReport({
      id: first.plan.id,
      status: "complete",
      framesDone: 2400,
      frames: 2400,
      message: "short",
      testedOnWindows: true,
      pictureSeconds: 100,
      audioSeconds: 100,
      validationOk: true,
      quality: "final",
    }, root);
    expect(short.accepted).toBe(false);
    expect(short.message).toContain("5 to 10 minutes");
    queueDailyEpisode(now, root);
    const done = recordKidsReport({
      id: first.plan.id,
      status: "complete",
      framesDone: frames,
      frames,
      message: "checked",
      testedOnWindows: true,
      pictureSeconds: seconds,
      audioSeconds: seconds,
      validationOk: true,
      quality: "final",
      outputPath: "C:\\Shorts-Desk\\data\\kids-episodes\\episode.mp4",
    }, root);
    expect(done.accepted).toBe(true);
    expect(todayJob(now, root)).toBeNull();
    const nextDay = queueDailyEpisode(new Date("2026-12-09T02:00:00.000Z"), root);
    expect(nextDay.plan.stage).toBe("story");
    expect(nextDay.plan.story?.id).not.toBe(first.plan.story?.id);
  });

  it("restores today's missing episode once and shows a Windows check without a Shorts job", () => {
    const root = useTemp();
    const now = new Date("2026-12-08T04:00:00.000Z");
    const first = ensureTodayEpisode(now, root);
    const again = ensureTodayEpisode(now, root);
    expect(first.duplicate).toBe(false);
    expect(first.status).toBe("queued");
    expect(first.plan.upload).toBe(false);
    expect(again.duplicate).toBe(true);
    expect(again.plan.id).toBe(first.plan.id);
    saveHostCheck({
      testedOnWindows: true,
      readyToRender: false,
      workerCommit: "e015095d15187d5027fd669528491e4baf88021d",
      updateMessage: "An approved Shorts Desk update is ready.",
      checks: [{ name: "blender", status: "fail", detail: "Blender 5.3 was not found. Nothing was rendered." }],
    }, root);
    const status = kidsDeskStatus(now, root);
    expect(status.status).toBe("queued");
    expect(status.testedOnWindows).toBe(true);
    expect(status.readyToRender).toBe(false);
    expect(status.hostCheck).toContain("blender");
    expect(status.updateMessage).toContain("approved");
    expect(todayJob(now, root)?.episode.upload).toBe(false);
  });

  it("does not start Blender from this Linux worker", () => {
    const queued = queueDailyEpisode(new Date("2026-12-08T03:00:00.000Z"), useTemp());
    const result = produceKidsOnWorker(queued.plan);
    expect(result.kidsReport?.testedOnWindows).toBe(false);
    expect(result.message).toContain("did not run on Windows");
    expect(result.message).toContain("Blender was not started");
  });
});

describe("diagnose script on this Linux host", () => {
  it("reports that Windows was not tested", () => {
    const script = readFileSync("python/shorts_worker/kids/diagnose-kids-host.ps1", "utf8");
    expect(script).not.toContain("??");
    expect(script).not.toContain("utf8NoBOM");
    expect(script).toContain("Windows_NT");
    const output = execFileSync("pwsh", ["-NoProfile", "-File", "python/shorts_worker/kids/diagnose-kids-host.ps1"], { encoding: "utf8" });
    const report = JSON.parse(output);
    expect(report.testedOnWindows).toBe(false);
    expect(report.readyToRender).toBe(false);
    expect(report.checks).toHaveLength(11);
    expect(report.checks.every((check: { status: string }) => check.status === "not_tested")).toBe(true);
  });
});
