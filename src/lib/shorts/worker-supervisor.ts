import { spawn, type ChildProcess } from "child_process";
import { join } from "path";
import { applyDeskUpdate, approvedCheckState, planDeskUpdate, rollbackDeskUpdate, writeUpdateStatus, type UpdatePlan } from "./self-update";
import { workerActivityPath, workerCanUpdate } from "./worker-activity";
import { acquireWorkerLock, type WorkerLock } from "./worker-lock";

export type WorkerHandle = {
  stop: () => void;
  wait: Promise<{ code: number; uptimeMs: number }>;
};

export function decideAfterExit(input: { code: number; uptimeMs: number; justUpdated: boolean; graceMs: number }) {
  if (input.justUpdated && input.code !== 0 && input.uptimeMs < input.graceMs) return "rollback" as const;
  return "restart" as const;
}

export function abortableSleep(ms: number, signal: AbortSignal) {
  return new Promise<void>((resolve) => {
    if (signal.aborted) return resolve();
    const timer = setTimeout(() => {
      signal.removeEventListener("abort", finish);
      resolve();
    }, ms);
    const finish = () => {
      clearTimeout(timer);
      resolve();
    };
    signal.addEventListener("abort", finish, { once: true });
  });
}

export async function runWorkerSupervisor(input: {
  cwd?: string;
  graceMs?: number;
  restartMs?: number;
  checkIntervalMs?: number;
  maxSpawns?: number;
  handleSignals?: boolean;
  log?: (message: string) => void;
  acquireLock?: () => WorkerLock | { busy: true };
  planUpdate?: () => Promise<UpdatePlan>;
  applyUpdate?: (plan: Extract<UpdatePlan, { action: "update" }>) => Promise<{ ok: boolean; message: string }>;
  rollback?: () => Promise<{ ok: boolean; message: string }>;
  spawnWorker?: () => WorkerHandle;
  watchUpdate?: (signal: AbortSignal) => Promise<"update" | "aborted">;
  sleep?: (ms: number) => Promise<void>;
}) {
  const cwd = input.cwd || process.cwd();
  const log = input.log || ((message: string) => console.log(message));
  const lock = (input.acquireLock || (() => acquireWorkerLock(join(cwd, "data", "worker.lock"))))();
  if ("busy" in lock) {
    log("The Shorts Desk worker is already running. A second copy was not started.");
    return;
  }
  let active: WorkerHandle | null = null;
  const shutdown = () => {
    active?.stop();
    lock.release();
    process.exit(0);
  };
  if (input.handleSignals) {
    process.on("SIGINT", shutdown);
    process.on("SIGTERM", shutdown);
  }
  const graceMs = input.graceMs ?? 20_000;
  const planUpdate = input.planUpdate || (() => planDeskUpdate(cwd, approvedCheckState));
  const applyUpdate = input.applyUpdate || ((plan: Extract<UpdatePlan, { action: "update" }>) => applyDeskUpdate(cwd, plan));
  const rollback = input.rollback || (() => rollbackDeskUpdate(cwd));
  const spawnWorker = input.spawnWorker || (() => spawnDeskWorker(cwd));
  const sleep = input.sleep || ((ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms)));
  let verify = false;
  let spawns = 0;
  let crashes = 0;
  try {
    while (!input.maxSpawns || spawns < input.maxSpawns) {
      if (!verify) {
        const plan = await planUpdate().catch(() => ({ action: "wait" as const, message: "GitHub could not be reached. The current worker stays running." }));
        log(plan.message);
        writeUpdateStatus(cwd, plan);
        if (plan.action === "update") {
          const applied = await applyUpdate(plan);
          log(applied.message);
          verify = applied.ok;
        }
      }
      spawns += 1;
      const abort = new AbortController();
      const handle = spawnWorker();
      active = handle;
      const watched = (input.watchUpdate || ((signal) => watchApprovedUpdate(cwd, input.checkIntervalMs ?? 180_000, signal, log))).call(null, abort.signal);
      const finished = await Promise.race([
        handle.wait.then((result) => ({ type: "exit" as const, result })),
        watched.then((kind) => ({ type: kind, result: { code: 0, uptimeMs: 0 } })),
      ]);
      abort.abort();
      if (finished.type === "update") {
        handle.stop();
        await handle.wait;
        const plan = await planUpdate().catch(() => ({ action: "wait" as const, message: "GitHub could not be reached. The current worker stays running." }));
        log(plan.message);
        writeUpdateStatus(cwd, plan);
        if (plan.action === "update") {
          const applied = await applyUpdate(plan);
          log(applied.message);
          writeUpdateStatus(cwd, { action: applied.ok ? "update" : "blocked", message: applied.message, target: plan.target });
          verify = applied.ok;
        }
        continue;
      }
      const result = finished.type === "exit" ? finished.result : await handle.wait;
      const decision = decideAfterExit({ ...result, justUpdated: verify, graceMs });
      if (decision === "rollback") {
        const restored = await rollback();
        log(restored.message);
        verify = false;
        continue;
      }
      verify = false;
      crashes = result.uptimeMs < graceMs ? crashes + 1 : 0;
      const restartMs = input.restartMs ?? 5_000;
      await sleep(Math.min(300_000, restartMs * Math.max(1, crashes)));
    }
  } finally {
    lock.release();
  }
}

async function watchApprovedUpdate(cwd: string, intervalMs: number, signal: AbortSignal, log: (message: string) => void) {
  const activity = workerActivityPath(cwd);
  while (!signal.aborted) {
    await abortableSleep(intervalMs, signal);
    if (signal.aborted) return "aborted" as const;
    if (!workerCanUpdate(activity)) {
      const message = "The worker is rendering, so the update waits. A second worker was not started.";
      log(message);
      writeUpdateStatus(cwd, { action: "wait", message });
      continue;
    }
    try {
      const plan = await planDeskUpdate(cwd, approvedCheckState);
      if (plan.action !== "current") log(plan.message);
      writeUpdateStatus(cwd, plan);
      if (plan.action === "update") return "update" as const;
    } catch {
      log("GitHub could not be reached. The current worker stays running.");
    }
  }
  return "aborted" as const;
}

function spawnDeskWorker(cwd: string): WorkerHandle {
  const started = Date.now();
  const child: ChildProcess = spawn(process.execPath, [join(cwd, "node_modules", "tsx", "dist", "cli.mjs"), join(cwd, "src", "worker.ts")], {
    cwd,
    env: { ...process.env, WORKER_LOOP: "1", SHORTS_WORKER_SUPERVISED: "1", SHORTS_DESK_ROOT: cwd },
    windowsHide: true,
    stdio: "inherit",
  });
  return {
    stop: () => child.kill("SIGTERM"),
    wait: new Promise((resolve) => {
      child.once("exit", (code) => resolve({ code: code ?? 1, uptimeMs: Date.now() - started }));
    }),
  };
}
