import { spawnSync } from "child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { abortableSleep, decideAfterExit, runWorkerSupervisor } from "../src/lib/shorts/worker-supervisor";
import { workerCanUpdate, writeWorkerActivity } from "../src/lib/shorts/worker-activity";
import {
  applyDeskUpdate,
  approvedCheckState,
  canonicalRepo,
  conclusionForCheck,
  planDeskUpdate,
  protectedUpdatePath,
  rollbackDeskUpdate,
} from "../src/lib/shorts/self-update";

const dirs: string[] = [];

function tempDir() {
  const dir = mkdtempSync(join(tmpdir(), "shorts-update-"));
  dirs.push(dir);
  return dir;
}

function git(cwd: string, args: string[]) {
  const result = spawnSync("git", args, { cwd, encoding: "utf8" });
  if (result.status !== 0) throw new Error(`${args.join(" ")} failed: ${result.stderr}`);
  return result.stdout.trim();
}

function pair() {
  const root = tempDir();
  const origin = join(root, "origin.git");
  const work = join(root, "work");
  const other = join(root, "other");
  git(root, ["init", "--bare", "-b", "main", origin]);
  git(root, ["clone", origin, work]);
  git(work, ["config", "user.email", "desk@example.com"]);
  git(work, ["config", "user.name", "Desk"]);
  writeFileSync(join(work, "version.txt"), "1\n");
  git(work, ["add", "version.txt"]);
  git(work, ["commit", "-m", "one"]);
  git(work, ["push", "origin", "HEAD:main"]);
  git(root, ["clone", origin, other]);
  git(other, ["config", "user.email", "desk@example.com"]);
  git(other, ["config", "user.name", "Desk"]);
  return { work, other };
}

function publish(other: string, version: string, extra?: { path: string; text: string }) {
  writeFileSync(join(other, "version.txt"), `${version}\n`);
  if (extra) {
    mkdirSync(join(other, extra.path, ".."), { recursive: true });
    writeFileSync(join(other, extra.path), extra.text);
    git(other, ["add", extra.path]);
  }
  git(other, ["add", "version.txt"]);
  git(other, ["commit", "-m", `version ${version}`]);
  git(other, ["push", "origin", "HEAD:main"]);
}

afterEach(() => {
  while (dirs.length) rmSync(dirs.pop() as string, { recursive: true, force: true });
});

describe("automatic Shorts Desk updates", () => {
  it("accepts only this repository and keeps settings files out of an update", () => {
    expect(canonicalRepo("https://github.com/faisal9233/Shorts-Desk.git")).toBe("faisal9233/Shorts-Desk");
    expect(canonicalRepo("git@github.com:faisal9233/Shorts-Desk.git")).toBe("faisal9233/Shorts-Desk");
    expect(canonicalRepo("https://github.com/faisal9233/NexaPilot-AI.git")).toBeNull();
    expect(canonicalRepo("https://user:token@github.com/faisal9233/Shorts-Desk.git")).toBeNull();
    expect(protectedUpdatePath(".env")).toBe(true);
    expect(protectedUpdatePath(".env.example")).toBe(false);
    expect(protectedUpdatePath(".env.local")).toBe(true);
    expect(protectedUpdatePath("data/shorts.sqlite")).toBe(true);
    expect(protectedUpdatePath("data/oauth-backup.json")).toBe(true);
    expect(protectedUpdatePath("src/lib/shorts/oauth.ts")).toBe(false);
    expect(conclusionForCheck([
      { name: "check", status: "completed", conclusion: "failure", started_at: "2026-11-30T00:00:00Z" },
      { name: "check", status: "completed", conclusion: "success", started_at: "2026-11-30T00:05:00Z" },
    ])).toBe("success");
    expect(conclusionForCheck([{ name: "check", status: "in_progress", conclusion: null, started_at: "2026-11-30T00:05:00Z" }])).toBe("pending");
  });

  it("reads the GitHub check without keeping the token in the result", async () => {
    const token = "github-check-token";
    let header = "";
    const state = await approvedCheckState("abc123", async (_url, init) => {
      header = new Headers(init?.headers).get("authorization") || "";
      return new Response(JSON.stringify({ check_runs: [{ name: "check", status: "completed", conclusion: "success", started_at: "2026-11-30T00:00:00Z" }] }), { status: 200 });
    }, token);
    expect(state).toBe("success");
    expect(header).toBe(`Bearer ${token}`);
    expect(state).not.toContain(token);
    let authorization: string | null = "unset";
    const publicState = await approvedCheckState("abc123", async (_url, init) => {
      authorization = new Headers(init?.headers).get("authorization");
      return new Response(JSON.stringify({ check_runs: [{ name: "check", status: "completed", conclusion: "success", started_at: "2026-11-30T00:00:00Z" }] }), { status: 200 });
    });
    expect(authorization).toBeNull();
    expect(publicState).toBe("success");
    const hidden = await approvedCheckState("abc123", async () => new Response(JSON.stringify({ message: "Not Found" }), { status: 404 }));
    expect(hidden).toBe("unavailable");
  });

  it("keeps running when the public check cannot be read", async () => {
    const { work, other } = pair();
    publish(other, "2");
    const plan = await planDeskUpdate(work, async () => "unavailable", { allowLocal: true });
    expect(plan.action).toBe("wait");
    expect(plan.message).toContain("could not be read");
    expect(plan.message.toLowerCase()).not.toContain("sign-in");
    expect(readFileSync(join(work, "version.txt"), "utf8")).toBe("1\n");
  });

  it("fast-forwards an approved update and restores the previous version without touching local files", async () => {
    const { work, other } = pair();
    mkdirSync(join(work, "data"), { recursive: true });
    writeFileSync(join(work, ".env"), "WORKER_TOKEN=local-worker-token\n");
    writeFileSync(join(work, "data", "video.txt"), "local video");
    publish(other, "2", { path: "package.json", text: "{\"name\":\"desk\"}\n" });
    const plan = await planDeskUpdate(work, async () => "success", { allowLocal: true });
    expect(plan.action).toBe("update");
    if (plan.action !== "update") return;
    expect(plan.install).toBe(true);
    const installs: string[] = [];
    const applied = await applyDeskUpdate(work, plan, undefined, async () => {
      installs.push(readFileSync(join(work, "version.txt"), "utf8"));
      return 0;
    });
    expect(applied.ok).toBe(true);
    expect(readFileSync(join(work, "version.txt"), "utf8")).toBe("2\n");
    expect(readFileSync(join(work, ".env"), "utf8")).toContain("local-worker-token");
    expect(readFileSync(join(work, "data", "video.txt"), "utf8")).toBe("local video");
    expect(installs).toEqual(["2\n"]);
    const restored = await rollbackDeskUpdate(work, undefined, async () => 0);
    expect(restored.ok).toBe(true);
    expect(readFileSync(join(work, "version.txt"), "utf8")).toBe("1\n");
    expect(readFileSync(join(work, ".env"), "utf8")).toContain("local-worker-token");
    expect(readFileSync(join(work, "data", "video.txt"), "utf8")).toBe("local video");
  });

  it("allows an update when the only tracked difference is a Windows line ending", async () => {
    const { work, other } = pair();
    writeFileSync(join(work, "version.txt"), "1\r\n");
    publish(other, "2");
    const plan = await planDeskUpdate(work, async () => "success", { allowLocal: true });
    expect(plan.action).toBe("update");
    expect(readFileSync(join(work, "version.txt"), "utf8")).toBe("1\r\n");
  });

  it("fast-forwards when main is behind GitHub even if HEAD is not", async () => {
    const plan = await planDeskUpdate("laptop-desk", async () => "success", {
      allowLocal: true,
      git: async (_cwd, args) => {
        const command = args.join(" ");
        if (command.startsWith("remote")) return { code: 0, stdout: "origin\t/tmp/shorts-desk (fetch)\n", stderr: "" };
        if (command.startsWith("status")) return { code: 0, stdout: "", stderr: "" };
        if (command.startsWith("fetch")) return { code: 0, stdout: "", stderr: "" };
        if (command === "rev-parse HEAD") return { code: 0, stdout: "local-head\n", stderr: "" };
        if (command.startsWith("rev-parse")) return { code: 0, stdout: "remote-main\n", stderr: "" };
        if (command.includes("--is-ancestor HEAD")) return { code: 1, stdout: "", stderr: "" };
        if (command.includes("--is-ancestor main")) return { code: 0, stdout: "", stderr: "" };
        if (command.startsWith("diff --name-only")) return { code: 0, stdout: "src/worker.ts\n", stderr: "" };
        return { code: 1, stdout: "", stderr: command };
      },
    });
    expect(plan.action).toBe("update");
  });

  it("does not download a failed check, a protected file, another project, or a dirty tree", async () => {
    const { work, other } = pair();
    publish(other, "2");
    const failed = await planDeskUpdate(work, async () => "failure", { allowLocal: true });
    expect(failed.action).toBe("blocked");
    expect(readFileSync(join(work, "version.txt"), "utf8")).toBe("1\n");

    publish(other, "3", { path: ".env", text: "WORKER_TOKEN=replaced\n" });
    writeFileSync(join(work, ".env"), "WORKER_TOKEN=keep\n");
    const protectedPlan = await planDeskUpdate(work, async () => "success", { allowLocal: true });
    expect(protectedPlan.message).toContain("local settings");
    expect(readFileSync(join(work, ".env"), "utf8")).toBe("WORKER_TOKEN=keep\n");

    writeFileSync(join(work, "version.txt"), "local edit\n");
    const dirty = await planDeskUpdate(work, async () => "success", { allowLocal: true });
    expect(dirty.message).toContain("Local edits");
    expect(readFileSync(join(work, "version.txt"), "utf8")).toBe("local edit\n");

    const wrong = await planDeskUpdate(work, async () => "success", {
      git: async (_cwd, args) => {
        if (args[0] === "fetch") throw new Error("fetched");
        if (args[0] === "remote") return { code: 0, stdout: "origin\thttps://github.com/faisal9233/NexaPilot-AI.git (fetch)\n", stderr: "" };
        return { code: 1, stdout: "", stderr: "" };
      },
    });
    expect(wrong.message).toContain("Another project");
  });

  it("rolls back a worker that exits immediately after an update and does not start a second copy", async () => {
    const messages: string[] = [];
    let spawns = 0;
    await runWorkerSupervisor({
      graceMs: 20_000,
      restartMs: 1,
      maxSpawns: 2,
      handleSignals: false,
      log: (message) => messages.push(message),
      acquireLock: () => ({ path: "test.lock", release() {} }),
      planUpdate: async () => spawns === 0
        ? { action: "update", message: "An approved Shorts Desk update is ready.", remote: "origin", target: "abc", install: false }
        : { action: "current", message: "Shorts Desk is already on the approved update." },
      applyUpdate: async () => ({ ok: true, message: "Shorts Desk updated from the approved GitHub version. The worker will restart." }),
      rollback: async () => ({ ok: true, message: "The new worker did not stay running. The previous Shorts Desk version was restored." }),
      sleep: async () => {},
      spawnWorker: () => {
        spawns += 1;
        return { stop() {}, wait: Promise.resolve({ code: spawns === 1 ? 1 : 0, uptimeMs: 20 }) };
      },
      watchUpdate: async (signal) => {
        await abortableSleep(30_000, signal);
        return "aborted";
      },
    });
    expect(spawns).toBe(2);
    expect(messages.join("\n")).toContain("previous Shorts Desk version was restored");
    const busy = await runWorkerSupervisor({
      maxSpawns: 1,
      handleSignals: false,
      acquireLock: () => ({ busy: true }),
      planUpdate: async () => { throw new Error("should not plan"); },
      spawnWorker: () => { throw new Error("should not spawn"); },
    });
    expect(busy).toBeUndefined();
  });

  it("does not update during a render, and a stale idle flag does not block recovery", () => {
    const dir = tempDir();
    const path = join(dir, "activity.json");
    writeWorkerActivity(path, "busy");
    expect(workerCanUpdate(path)).toBe(false);
    expect(workerCanUpdate(path, Date.now() + 10 * 60 * 1000)).toBe(false);
    writeWorkerActivity(path, "idle");
    expect(workerCanUpdate(path)).toBe(true);
    expect(workerCanUpdate(path, Date.now() + 10 * 60 * 1000)).toBe(true);
    expect(workerCanUpdate(join(dir, "missing.json"))).toBe(true);
    expect(decideAfterExit({ code: 1, uptimeMs: 100, justUpdated: true, graceMs: 20_000 })).toBe("rollback");
    expect(decideAfterExit({ code: 1, uptimeMs: 100, justUpdated: false, graceMs: 20_000 })).toBe("restart");
    expect(decideAfterExit({ code: 0, uptimeMs: 100, justUpdated: false, graceMs: 20_000 })).toBe("restart");
  });
});

describe("lock file rewritten by npm", () => {
  it("is not treated as an owner's edit", async () => {
    const { onlyLockfileEdited } = await import("@/lib/shorts/self-update");
    expect(onlyLockfileEdited(" M package-lock.json\n?? notes.txt\n")).toBe(true);
    expect(onlyLockfileEdited(" M package-lock.json\n M src/worker.ts\n")).toBe(false);
    expect(onlyLockfileEdited("?? notes.txt\n")).toBe(false);
  });
});
