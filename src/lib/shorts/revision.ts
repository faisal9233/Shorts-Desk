import { execFileSync } from "child_process";

let cached: string | undefined;

export function workerRevision() {
  if (cached !== undefined) return cached;
  try {
    const sha = execFileSync("git", ["rev-parse", "HEAD"], { encoding: "utf8", timeout: 5_000, windowsHide: true }).trim();
    cached = /^[0-9a-f]{7,40}$/i.test(sha) ? sha : "";
  } catch {
    cached = "";
  }
  return cached;
}
