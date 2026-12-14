import { spawn } from "child_process";
import { mkdirSync, readFileSync, writeFileSync } from "fs";
import { join } from "path";

export const DESK_REPO = "faisal9233/Shorts-Desk";

export type CheckState = "success" | "pending" | "failure" | "missing" | "unavailable";

export type GitResult = { code: number; stdout: string; stderr: string };
export type GitRunner = (cwd: string, args: string[]) => Promise<GitResult>;

export type UpdatePlan =
  | { action: "current"; message: string }
  | { action: "wait"; message: string }
  | { action: "blocked"; message: string }
  | { action: "update"; message: string; remote: string; target: string; install: boolean };

type UpdateRecord = { backup: string; target: string; install: boolean; phase: "applying" | "ready" | "rolled-back" };

const CURRENT = "Shorts Desk is already on the approved update.";
const WAITING = "The latest Shorts Desk update is waiting for the GitHub check. The current worker stays running.";
const UNAVAILABLE = "The public Shorts Desk check could not be read. The current worker stays running.";
const OFFLINE = "GitHub could not be reached. The current worker stays running.";
const WRONG_REPO = "This folder is not the Shorts Desk repository. No update was downloaded.";
const OTHER_PROJECT = "Another project was left unchanged. No update was downloaded.";
const EMBEDDED = "The GitHub address has a saved token in it. No update was downloaded.";
const DIRTY = "Local edits to Shorts Desk files were left in place. No update was downloaded.";
const DIVERGED = "The local Shorts Desk history is not a straight update from GitHub. No update was downloaded.";
const PROTECTED = "The update would replace local settings or saved videos. No update was downloaded.";
const FAILED_CHECK = "The latest Shorts Desk update did not pass the GitHub check. The current worker stays running.";

export function repoPath(url: string) {
  const trimmed = url.trim();
  if (!trimmed || /\s/.test(trimmed) || /nexapilot/i.test(trimmed)) return null;
  if (trimmed.startsWith("git@github.com:")) return cleanPath(trimmed.slice("git@github.com:".length));
  if (trimmed.startsWith("ssh://git@github.com/")) return cleanPath(trimmed.slice("ssh://git@github.com/".length));
  try {
    const parsed = new URL(trimmed);
    if (parsed.protocol !== "https:" || parsed.hostname !== "github.com") return null;
    return cleanPath(parsed.pathname);
  } catch {
    return null;
  }
}

export function canonicalRepo(url: string) {
  if (hasEmbeddedSecret(url)) return null;
  const path = repoPath(url);
  return path === DESK_REPO ? path : null;
}

export function hasEmbeddedSecret(url: string) {
  try {
    const parsed = new URL(url);
    return Boolean(parsed.username || parsed.password);
  } catch {
    return false;
  }
}

export function protectedUpdatePath(file: string) {
  const path = file.replace(/\\/g, "/").replace(/^\.\//, "");
  if (!path || path === ".." || path.startsWith("../") || path.includes("/../")) return true;
  if (path === ".env" || (path.startsWith(".env.") && path !== ".env.example")) return true;
  if (path === "data" || path.startsWith("data/")) return true;
  if (path.endsWith(".pem")) return true;
  if (/nexapilot/i.test(path)) return true;
  return /(^|\/)(credentials|client_secret|token)\b/i.test(path);
}

export function onlyLockfileEdited(porcelain: string) {
  const tracked = porcelain.split(/\r?\n/).filter((line) => line.length > 0 && !line.startsWith("??"));
  return tracked.length > 0 && tracked.every((line) => /^ M package-lock\.json$/.test(line));
}

export function hasTrackedEdits(porcelain: string) {
  return porcelain.split(/\r?\n/).some((line) => line.length > 0 && !line.startsWith("??"));
}

export function conclusionForCheck(runs: Array<{ name?: string; status?: string; conclusion?: string | null; started_at?: string }>): CheckState {
  const named = runs.filter((run) => run.name === "check");
  if (!named.length) return "missing";
  const latest = [...named].sort((left, right) => (right.started_at || "").localeCompare(left.started_at || ""))[0];
  if (!latest || latest.status !== "completed") return "pending";
  return latest.conclusion === "success" ? "success" : "failure";
}

export function deskRemote(remoteList: string, accept: (url: string) => boolean = (url) => canonicalRepo(url) === DESK_REPO) {
  const matches: Array<{ name: string; url: string }> = [];
  for (const line of remoteList.split(/\r?\n/)) {
    const match = line.match(/^(\S+)\s+(\S+)\s+\(fetch\)$/);
    if (!match || !accept(match[2])) continue;
    matches.push({ name: match[1], url: match[2] });
  }
  return matches.find((item) => item.name === "origin") || matches.find((item) => item.name === "github") || matches[0] || null;
}

export function runGit(cwd: string, args: string[]) {
  const publicArgs = args[0] === "fetch" || args[0] === "clone" ? ["-c", "credential.helper=", ...args] : args;
  return new Promise<GitResult>((resolve) => {
    const child = spawn("git", publicArgs, {
      cwd,
      env: { ...process.env, GIT_TERMINAL_PROMPT: "0", GCM_INTERACTIVE: "Never" },
      windowsHide: true,
    });
    let stdout = "";
    let stderr = "";
    let settled = false;
    const finish = (result: GitResult) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      resolve(result);
    };
    const timer = setTimeout(() => {
      child.kill();
      finish({ code: 124, stdout, stderr: `${stderr}\nGit timed out.`.trim() });
    }, 45_000);
    child.stdout.on("data", (chunk) => {
      stdout += String(chunk);
    });
    child.stderr.on("data", (chunk) => {
      stderr += String(chunk);
    });
    child.on("close", (code) => finish({ code: code ?? 1, stdout, stderr }));
    child.on("error", () => finish({ code: 1, stdout, stderr: stderr || "Git could not be started." }));
  });
}

export async function planDeskUpdate(
  cwd: string,
  check: (sha: string) => Promise<CheckState>,
  options: { git?: GitRunner; allowLocal?: boolean } = {},
): Promise<UpdatePlan> {
  const git = options.git || runGit;
  const remotes = await git(cwd, ["remote", "-v"]);
  if (remotes.code !== 0) return { action: "blocked", message: WRONG_REPO };
  if (/nexapilot/i.test(remotes.stdout)) return { action: "blocked", message: OTHER_PROJECT };
  const remote = deskRemote(remotes.stdout, (url) => remoteAccepted(url, options.allowLocal === true));
  if (!remote) {
    const embedded = remotes.stdout.split(/\r?\n/).some((line) => {
      const match = line.match(/^(\S+)\s+(\S+)\s+\(fetch\)$/);
      return Boolean(match && repoPath(match[2]) === DESK_REPO && hasEmbeddedSecret(match[2]));
    });
    return { action: "blocked", message: embedded ? EMBEDDED : WRONG_REPO };
  }
  let status = await git(cwd, ["status", "--porcelain"]);
  if (status.code !== 0) return { action: "blocked", message: DIRTY };
  if (onlyLockfileEdited(status.stdout)) {
    // npm rewrites package-lock.json on some laptops; that is not an owner's edit, so it must not stop updates.
    await git(cwd, ["checkout", "--", "package-lock.json"]);
    status = await git(cwd, ["status", "--porcelain"]);
    if (status.code !== 0) return { action: "blocked", message: DIRTY };
  }
  if (hasTrackedEdits(status.stdout)) {
    const worktree = await git(cwd, ["diff", "--ignore-cr-at-eol", "--quiet"]);
    const staged = await git(cwd, ["diff", "--cached", "--ignore-cr-at-eol", "--quiet"]);
    if (worktree.code !== 0 || staged.code !== 0) return { action: "blocked", message: DIRTY };
  }
  const fetched = await git(cwd, ["fetch", remote.name, "main"]);
  if (fetched.code !== 0) return { action: "wait", message: OFFLINE };
  const local = await git(cwd, ["rev-parse", "HEAD"]);
  const target = await git(cwd, ["rev-parse", `${remote.name}/main`]);
  if (local.code !== 0 || target.code !== 0) return { action: "wait", message: OFFLINE };
  const to = target.stdout.trim();
  if (local.stdout.trim() === to) return { action: "current", message: CURRENT };
  const headAncestor = await git(cwd, ["merge-base", "--is-ancestor", "HEAD", `${remote.name}/main`]);
  const mainAncestor = headAncestor.code === 0 ? headAncestor : await git(cwd, ["merge-base", "--is-ancestor", "main", `${remote.name}/main`]);
  if (mainAncestor.code !== 0) return { action: "blocked", message: DIVERGED };
  const names = await git(cwd, ["diff", "--name-only", "HEAD", `${remote.name}/main`]);
  if (names.code !== 0) return { action: "wait", message: OFFLINE };
  const files = names.stdout.split(/\r?\n/).map((file) => file.trim()).filter(Boolean);
  if (files.some(protectedUpdatePath)) return { action: "blocked", message: PROTECTED };
  const state = await check(to);
  if (state === "success") {
    return {
      action: "update",
      message: "An approved Shorts Desk update is ready.",
      remote: remote.name,
      target: to,
      install: files.some((file) => file === "package.json" || file === "package-lock.json"),
    };
  }
  if (state === "failure") return { action: "blocked", message: FAILED_CHECK };
  if (state === "unavailable") return { action: "wait", message: UNAVAILABLE };
  return { action: "wait", message: WAITING };
}

export async function applyDeskUpdate(
  cwd: string,
  plan: Extract<UpdatePlan, { action: "update" }>,
  git: GitRunner = runGit,
  install: (cwd: string) => Promise<number> = npmCi,
) {
  const backup = await git(cwd, ["rev-parse", "HEAD"]);
  const sha = backup.stdout.trim();
  if (backup.code !== 0 || !sha) return { ok: false, message: "The current version could not be saved. No update was installed." };
  const branch = await git(cwd, ["branch", "-f", "worker-last-good", sha]);
  if (branch.code !== 0) return { ok: false, message: "The current version could not be saved. No update was installed." };
  writeRecord(cwd, { backup: sha, target: plan.target, install: plan.install, phase: "applying" });
  const checkout = await git(cwd, ["checkout", "main"]);
  if (checkout.code !== 0) {
    await git(cwd, ["reset", "--hard", sha]);
    return { ok: false, message: "Shorts Desk could not switch to main. The current version stays." };
  }
  const merged = await git(cwd, ["merge", "--ff-only", `${plan.remote}/main`]);
  if (merged.code !== 0) {
    await git(cwd, ["merge", "--abort"]);
    await git(cwd, ["reset", "--hard", "worker-last-good"]);
    return { ok: false, message: "The update was not a straight fast-forward. The current version stays." };
  }
  if (plan.install) {
    const installed = await install(cwd);
    if (installed !== 0) {
      await rollbackDeskUpdate(cwd, git, install);
      return { ok: false, message: "The update did not install. The previous version was restored." };
    }
  }
  writeRecord(cwd, { backup: sha, target: plan.target, install: plan.install, phase: "ready" });
  return { ok: true, message: "Shorts Desk updated from the approved GitHub version. The worker will restart." };
}

export async function rollbackDeskUpdate(cwd: string, git: GitRunner = runGit, install: (cwd: string) => Promise<number> = npmCi) {
  const record = readRecord(cwd);
  if (!record) return { ok: false, message: "There is no saved Shorts Desk version to restore." };
  const reset = await git(cwd, ["reset", "--hard", "worker-last-good"]);
  if (reset.code !== 0) return { ok: false, message: "The previous Shorts Desk version could not be restored." };
  if (record.install) {
    const installed = await install(cwd);
    if (installed !== 0) return { ok: false, message: "The previous version was restored, but its install did not finish." };
  }
  writeRecord(cwd, { ...record, phase: "rolled-back" });
  return { ok: true, message: "The new worker did not stay running. The previous Shorts Desk version was restored." };
}

export function npmCi(cwd: string) {
  return new Promise<number>((resolve) => {
    const child = spawn("npm", ["ci", "--include=dev"], {
      cwd,
      shell: process.platform === "win32",
      env: { ...process.env, NODE_ENV: "development", GIT_TERMINAL_PROMPT: "0" },
      windowsHide: true,
      stdio: "ignore",
    });
    child.on("close", (code) => resolve(code ?? 1));
  });
}

export async function approvedCheckState(sha: string, fetchImpl: typeof fetch = fetch, token?: string): Promise<CheckState> {
  const headers: Record<string, string> = {
    Accept: "application/vnd.github+json",
    "User-Agent": "shorts-desk",
    "X-GitHub-Api-Version": "2022-11-28",
  };
  if (token) headers.Authorization = `Bearer ${token}`;
  try {
    const response = await fetchImpl(`https://api.github.com/repos/${DESK_REPO}/commits/${sha}/check-runs?per_page=20`, { headers });
    if (response.status === 401 || response.status === 403 || response.status === 404) return "unavailable";
    if (!response.ok) return "pending";
    const body = (await response.json()) as { check_runs?: Array<{ name?: string; status?: string; conclusion?: string | null; started_at?: string }> };
    return conclusionForCheck(body.check_runs || []);
  } catch {
    return "unavailable";
  }
}

function remoteAccepted(url: string, allowLocal: boolean) {
  if (canonicalRepo(url)) return true;
  if (!allowLocal || /nexapilot/i.test(url) || hasEmbeddedSecret(url)) return false;
  return url.startsWith("/") || url.startsWith("file:") || /^[A-Za-z]:[\\/]/.test(url);
}

function cleanPath(value: string) {
  return value.replace(/^\/+/, "").replace(/\.git$/, "").replace(/\/$/, "");
}

export function updateStatusPath(cwd: string) {
  return join(cwd, "data", "worker-update-status.json");
}

export function writeUpdateStatus(cwd: string, status: { action: string; message: string; target?: string }) {
  const path = updateStatusPath(cwd);
  mkdirSync(join(cwd, "data"), { recursive: true });
  writeFileSync(path, `${JSON.stringify({ ...status, at: new Date().toISOString() })}\n`, { mode: 0o600 });
}

export function readUpdateStatus(cwd = process.cwd()) {
  try {
    const body = JSON.parse(readFileSync(updateStatusPath(cwd), "utf8")) as { action?: string; message?: string; target?: string };
    return {
      action: typeof body.action === "string" ? body.action.slice(0, 40) : "",
      message: typeof body.message === "string" ? body.message.slice(0, 500) : "",
      target: typeof body.target === "string" ? body.target.slice(0, 80) : "",
    };
  } catch {
    return { action: "", message: "", target: "" };
  }
}

function recordPath(cwd: string) {
  return join(cwd, "data", "worker-update.json");
}

function writeRecord(cwd: string, record: UpdateRecord) {
  const path = recordPath(cwd);
  mkdirSync(join(cwd, "data"), { recursive: true });
  writeFileSync(path, `${JSON.stringify(record)}\n`, { mode: 0o600 });
}

function readRecord(cwd: string): UpdateRecord | null {
  try {
    const body = JSON.parse(readFileSync(recordPath(cwd), "utf8")) as UpdateRecord;
    if (!body.backup || !body.target) return null;
    return body;
  } catch {
    return null;
  }
}
