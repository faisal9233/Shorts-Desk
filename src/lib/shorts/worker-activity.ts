import { mkdirSync, readFileSync, writeFileSync } from "fs";
import { dirname, join } from "path";

export function workerActivityPath(cwd = process.cwd()) {
  return process.env.SHORTS_WORKER_ACTIVITY || join(cwd, "data", "worker-activity.json");
}

export function writeWorkerActivity(path: string, state: "idle" | "busy") {
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, `${JSON.stringify({ state, at: new Date().toISOString() })}\n`);
}

export function workerCanUpdate(path: string, now = Date.now(), maxAgeMs = 120_000) {
  void now;
  void maxAgeMs;
  try {
    const body = JSON.parse(readFileSync(path, "utf8")) as { state?: string };
    return body.state !== "busy";
  } catch {
    return true;
  }
}
