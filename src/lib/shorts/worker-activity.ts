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
  try {
    const body = JSON.parse(readFileSync(path, "utf8")) as { state?: string; at?: string };
    if (body.state !== "idle" || !body.at) return false;
    const age = now - Date.parse(body.at);
    return age >= 0 && age <= maxAgeMs;
  } catch {
    return false;
  }
}
