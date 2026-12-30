import { spawn, spawnSync } from "child_process";
import { closeSync, existsSync, mkdirSync, openSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "fs";
import { join } from "path";
import type { Chapter } from "./marketing";
import { publishStudioRun } from "./uploaders";

/**
 * The laptop side of the kids studio. Each worker poll calls tickStudio once:
 * it keeps one Python render running at a time, restarts a render the laptop lost (sleep, reboot),
 * asks the desk for the next job when nothing is running, and uploads finished videos.
 */

/**
 * Changing this id makes every laptop throw away its studio runs once (videos made or being made),
 * so the studio starts fresh from topic #1. The desk ignores runs from a laptop that has not done it yet.
 */
export const STUDIO_RESET_ID = "2026-12-15-lessons";

/**
 * Dunya Ki Sair's fresh start: the first test videos (Lahore, Karachi) were made with the old look, so the laptop deletes
 * every Dunya Ki Sair run it keeps, once, and every city is made new with the new cuts, title banner and warm grade.
 */
export const WHY_RESET_ID = "2026-12-30-new-city-look";

function resetIdOf(profile?: StudioProfile) {
  return profile?.resetId || STUDIO_RESET_ID;
}

export function studioResetPath(root: string, profile?: StudioProfile) {
  return join(root, "data", profile?.resetFile || "studio-reset.json");
}

export function studioResetDone(root: string, profile?: StudioProfile) {
  try {
    return (JSON.parse(readFileSync(studioResetPath(root, profile), "utf8")) as { id?: string }).id === resetIdOf(profile);
  } catch {
    return false;
  }
}

function stopRender(pid: number) {
  if (!Number.isInteger(pid) || pid <= 0) return;
  try {
    if (process.platform === "win32") spawnSync("taskkill", ["/PID", String(pid), "/T", "/F"], { windowsHide: true });
    else process.kill(pid, "SIGTERM");
  } catch {
    // Already stopped.
  }
}

/** Stops any studio render and deletes every studio run kept on this laptop. Returns how many runs were removed. */
export function resetStudioFolder(root: string, alive: (pid: number) => boolean = processAlive, profile?: StudioProfile) {
  const folder = studioFolder(root, profile);
  let removed = 0;
  if (existsSync(folder)) {
    for (const name of readdirSync(folder)) {
      const dir = join(folder, name);
      const started = readJson<Started>(join(dir, "started.json"));
      if (started && alive(started.pid)) stopRender(started.pid);
      rmSync(dir, { recursive: true, force: true });
      removed += 1;
    }
  }
  mkdirSync(join(root, "data"), { recursive: true });
  writeJson(studioResetPath(root, profile), { id: resetIdOf(profile) });
  return removed;
}

export const PUBLISH_RETRY_MS = 10 * 60_000;
const MAX_STARTS = 3;
const RETRY_FAILED_MS = 2 * 60_000;
const KEEP_VIDEO_DAYS = 7;
/** The Marketing Agent is tried this many times (10 minutes apart) before the video counts as finished without it. */
export const MARKETING_TRIES = 6;

type Started = { pid: number; at: number; starts: number; paused?: boolean };
type Status = { state: "done" | "failed"; at?: number; video?: string; thumbnail?: string; short?: string; chapters?: Chapter[]; seconds?: number; reason?: string };
type LaptopJobFile = { runId: string; day?: string; topic?: { no: number } } & Record<string, unknown>;
type LaptopRunReport = { runId: string; day: string; topicNo: number; state: "rendering" | "made" | "published" | "failed"; title?: string; seconds?: number; youtubeUrl?: string; facebookUrl?: string; shortUrl?: string };
type Published = { at: number; final: boolean; marketingTries?: number; results: Array<{ platform: string; ok: boolean; message: string; url?: string }> };

export type SpawnRender = (input: { command: string[]; cwd: string; env: NodeJS.ProcessEnv; logFile: string }) => number | null;

export function studioPython(env: NodeJS.ProcessEnv = process.env, platform = process.platform) {
  const chosen = (env.SHORTS_PYTHON || (platform === "win32" ? "py -3" : "python3")).trim().replace(/^"(.*)"$/, "$1");
  if (existsSync(chosen)) return [chosen]; // a full path, which may contain spaces
  return chosen.split(/\s+/).filter(Boolean);
}

/** One studio on the laptop: where its runs live, which Python module makes a video, and which desk routes it talks to. */
export type StudioProfile = { name: string; folder: string; module: string; api: string; reset: boolean; resetId?: string; resetFile?: string };

export const KIDS_PROFILE: StudioProfile = { name: "Studio", folder: "studio", module: "shorts_worker.kids_studio.run", api: "/api/studio/worker", reset: true };
export const WHY_PROFILE: StudioProfile = {
  name: "Dunya Ki Sair",
  folder: "why-studio",
  module: "shorts_worker.why_studio.run",
  api: "/api/why/worker",
  reset: true,
  resetId: WHY_RESET_ID,
  resetFile: "why-studio-reset.json",
};

export function studioFolder(root: string, profile: StudioProfile = KIDS_PROFILE) {
  return join(root, "data", profile.folder);
}

/**
 * Stops this studio's running render so another studio can go first (the kids video never waits for Dunya Ki Sair).
 * The run is marked paused: it starts again later and resumes, and the pause does not count as a failed start.
 */
export function pauseStudio(root: string, profile: StudioProfile, alive: (pid: number) => boolean = processAlive, stop: (pid: number) => void = stopRender) {
  const folder = studioFolder(root, profile);
  if (!existsSync(folder)) return 0;
  let paused = 0;
  for (const name of readdirSync(folder)) {
    const dir = join(folder, name);
    if (existsSync(join(dir, "status.json"))) continue;
    const started = readJson<Started>(join(dir, "started.json"));
    if (!started || !alive(started.pid)) continue;
    stop(started.pid);
    writeJson(join(dir, "started.json"), { ...started, paused: true } satisfies Started);
    paused += 1;
  }
  return paused;
}

/** True while a render of this studio is running on the laptop. Studios take turns, so two videos never render at once. */
export function studioRendering(root: string, profile: StudioProfile, alive: (pid: number) => boolean = processAlive) {
  const folder = studioFolder(root, profile);
  if (!existsSync(folder)) return false;
  return readdirSync(folder).some((name) => {
    const dir = join(folder, name);
    if (existsSync(join(dir, "status.json"))) return false;
    const started = readJson<Started>(join(dir, "started.json"));
    return Boolean(started && alive(started.pid));
  });
}

function readJson<T>(file: string): T | null {
  try {
    return JSON.parse(readFileSync(file, "utf8")) as T;
  } catch {
    return null;
  }
}

function writeJson(file: string, value: unknown) {
  writeFileSync(file, JSON.stringify(value, null, 2));
}

export function processAlive(pid: number) {
  if (!Number.isInteger(pid) || pid <= 0) return false;
  try {
    process.kill(pid, 0);
    return true;
  } catch (error) {
    return (error as NodeJS.ErrnoException).code === "EPERM";
  }
}

const spawnDetached: SpawnRender = ({ command, cwd, env, logFile }) => {
  const log = openSync(logFile, "a");
  try {
    const child = spawn(command[0], command.slice(1), { cwd, env, detached: true, stdio: ["ignore", log, log], windowsHide: true });
    child.on("error", () => undefined);
    child.unref();
    return child.pid ?? null;
  } finally {
    closeSync(log);
  }
};

/**
 * A finished upload, or one the platform already has, counts as done. The Marketing Agent (playlist, Short, chapters)
 * is tried again on later checks, up to MARKETING_TRIES times, then left as it is.
 */
export function publishFinal(results: Published["results"], marketingTries = 0) {
  const uploads = results.filter((result) => result.platform !== "marketing");
  if (!uploads.length || !uploads.every((result) => result.ok || /already uploaded/i.test(result.message))) return false;
  const marketing = results.find((result) => result.platform === "marketing");
  return !marketing || marketing.ok || marketingTries >= MARKETING_TRIES;
}

export async function tickStudio(input: {
  deskUrl: string;
  token: string;
  root: string;
  fetchImpl?: typeof fetch;
  spawnRender?: SpawnRender;
  alive?: (pid: number) => boolean;
  publish?: typeof publishStudioRun;
  now?: number;
  env?: NodeJS.ProcessEnv;
  profile?: StudioProfile;
  /** Other studios on this laptop: while one of them renders, this one starts nothing new. */
  waitFor?: StudioProfile[];
  /** Other studios this one goes before: when this one has a video to make, their render is paused (it resumes later). */
  preempt?: StudioProfile[];
  stop?: (pid: number) => void;
}): Promise<string> {
  const profile = input.profile || KIDS_PROFILE;
  const fetchImpl = input.fetchImpl || fetch;
  const spawnRender = input.spawnRender || spawnDetached;
  const alive = input.alive || processAlive;
  const publish = input.publish || publishStudioRun;
  const now = input.now ?? Date.now();
  const env = input.env || process.env;
  const deskUrl = input.deskUrl.replace(/\/$/, "");
  const headers = { authorization: `Bearer ${input.token}`, "content-type": "application/json" };
  const folder = studioFolder(input.root, profile);
  const api = `${deskUrl}${profile.api}`;
  const resetMessage =
    !profile.reset || studioResetDone(input.root, profile) ? "" : `${profile.name}: started fresh; removed ${resetStudioFolder(input.root, alive, profile)} old run(s) from this laptop.`;
  mkdirSync(folder, { recursive: true });

  const launch = (runDir: string, previous: Started | null) => {
    const command = [...studioPython(env), "-m", profile.module, "--job", join(runDir, "job.json"), "--root", input.root];
    const pid = spawnRender({
      command,
      cwd: join(input.root, "python"),
      env: { ...env, SHORTS_DESK_URL: deskUrl, WORKER_TOKEN: input.token, SHORTS_DESK_ROOT: input.root, PYTHONIOENCODING: "utf-8", PYTHONUNBUFFERED: "1" },
      logFile: join(runDir, "render.log"),
    });
    if (!pid) {
      const runId = readJson<{ runId?: string }>(join(runDir, "job.json"))?.runId || "";
      void fetchImpl(`${api}/report`, {
        method: "POST",
        headers,
        body: JSON.stringify({ runId, agent: "voice", status: "blocked", message: `The laptop could not start Python (${studioPython(env).join(" ")}). Run the installer again, or set SHORTS_PYTHON to python.exe.` }),
      }).catch(() => undefined);
      return false;
    }
    writeJson(join(runDir, "started.json"), { pid, at: now, starts: (previous?.starts || 0) + (previous?.paused ? 0 : 1) } satisfies Started);
    return true;
  };

  const messages: string[] = resetMessage ? [resetMessage] : [];
  const preempt = input.preempt || [];
  // Before this studio starts a render, a studio it goes before is paused (its work is kept and resumes later).
  const start = (runDir: string, previous: Started | null) => {
    for (const other of preempt) {
      const paused = pauseStudio(input.root, other, alive, input.stop || stopRender);
      if (paused) messages.push(`${other.name}: paused so ${profile.name} goes first; it resumes afterwards.`);
    }
    return launch(runDir, previous);
  };
  let busy = (input.waitFor || []).filter((other) => !preempt.includes(other)).some((other) => studioRendering(input.root, other, alive));
  if (busy) messages.push(`${profile.name}: waits while another studio renders on this laptop.`);
  const runs = readdirSync(folder)
    .map((name) => join(folder, name))
    .filter((dir) => existsSync(join(dir, "job.json")))
    .sort((a, b) => statSync(a).mtimeMs - statSync(b).mtimeMs);
  const known: Array<{ dir: string; job: LaptopJobFile; laptop: LaptopRunReport }> = [];
  const toPublish: Array<{ dir: string; runId: string; status: Status }> = [];

  // 1. Look at every run kept on this laptop: restart a lost render, note what is done.
  for (const runDir of runs) {
    const job = readJson<LaptopJobFile>(join(runDir, "job.json"));
    if (!job?.runId) continue;
    const runId = job.runId;
    let status = readJson<Status>(join(runDir, "status.json"));
    // A render Python gave up on (a first-time install, a lost download) is tried again a little later, up to MAX_STARTS.
    if (status?.state === "failed" && typeof status.at === "number") {
      const tries = readJson<Started>(join(runDir, "started.json"))?.starts || 0;
      if (tries < MAX_STARTS && now - status.at * 1000 >= RETRY_FAILED_MS) {
        rmSync(join(runDir, "status.json"), { force: true });
        status = null;
      }
    }
    const published = readJson<Published>(join(runDir, "published.json"));
    if (status?.state === "done") {
      const video = status.video || join(runDir, "video.mp4");
      if (published?.final) {
        if (now - published.at > KEEP_VIDEO_DAYS * 86_400_000) {
          for (const file of [video, status.short]) if (file && existsSync(file)) rmSync(file, { force: true });
        }
      } else if (!published || now - published.at >= PUBLISH_RETRY_MS) {
        toPublish.push({ dir: runDir, runId, status });
      }
    } else if (status?.state !== "failed") {
      const started = readJson<Started>(join(runDir, "started.json"));
      if (started && alive(started.pid)) {
        busy = true;
        messages.push(`${profile.name} ${runId}: the video is being made on this laptop.`);
      } else if (started && started.starts >= MAX_STARTS) {
        status = { state: "failed", reason: `The render stopped ${started.starts} times.` };
        writeJson(join(runDir, "status.json"), status);
        await fetchImpl(`${api}/report`, {
          method: "POST",
          headers,
          body: JSON.stringify({ runId, agent: "animation", status: "failed", message: `The laptop render stopped ${started.starts} times. See render.log in the run folder.` }),
        }).catch(() => undefined);
      } else if (!busy) {
        busy = start(runDir, started);
        messages.push(busy ? `${profile.name} ${runId}: ${started ? "restarted" : "started"} the video render.` : `${profile.name} ${runId}: Python could not be started.`);
      }
    }
    if (job.day && job.topic?.no) {
      const urls = Object.fromEntries(
        (published?.results || []).filter((result) => result.ok && result.url).map((result) => [result.platform === "marketing" ? "shortUrl" : `${result.platform}Url`, result.url]),
      );
      const state = status?.state === "failed" ? "failed" : status?.state === "done" ? (published?.final ? "published" : "made") : "rendering";
      const title = (job.episode as { title_ur?: unknown } | undefined)?.title_ur;
      known.push({ dir: runDir, job, laptop: { runId, day: job.day, topicNo: job.topic.no, state, ...(typeof title === "string" ? { title: title.slice(0, 200) } : {}), ...(status?.seconds ? { seconds: status.seconds } : {}), ...urls } });
    }
  }

  // 2. Tell the desk what this laptop keeps; it takes back runs it forgot, and hands over today's job when the laptop is free.
  const recent = known.slice(-40);
  const ask = async (restore: LaptopJobFile[]) => {
    const response = await fetchImpl(`${api}/next`, {
      method: "POST",
      headers,
      body: JSON.stringify({ busy, resetAck: resetIdOf(profile), runs: recent.map((run) => run.laptop), ...(restore.length ? { restore } : {}) }),
    });
    if (!response.ok) return null;
    return (await response.json().catch(() => null)) as { job?: LaptopJobFile | null; missing?: string[]; restored?: number } | null;
  };
  let answer = await ask([]);
  if (answer?.missing?.length) {
    const restore = recent.filter((run) => answer!.missing!.includes(run.laptop.runId)).map((run) => run.job).slice(0, 10);
    answer = await ask(restore);
    if (answer?.restored) messages.push(`${profile.name}: gave the desk back ${answer.restored} run(s) it lost in a restart.`);
  }
  const job = answer?.job;
  if (!busy && job?.runId && /^[\w-]{1,80}$/.test(job.runId)) {
    const runDir = join(folder, job.runId);
    mkdirSync(runDir, { recursive: true });
    writeJson(join(runDir, "job.json"), job);
    busy = start(runDir, null);
    messages.push(busy ? `${profile.name} ${job.runId}: started today's video.` : `${profile.name} ${job.runId}: Python could not be started.`);
  }

  // 3. Upload finished videos (the desk decides if uploads are armed and connected).
  for (const item of toPublish) {
    const video = item.status.video || join(item.dir, "video.mp4");
    if (!existsSync(video)) {
      writeJson(join(item.dir, "published.json"), { at: now, final: true, results: [{ platform: "laptop", ok: false, message: "The video file is gone from the laptop." }] } satisfies Published);
      continue;
    }
    const thumbnail = item.status.thumbnail && existsSync(item.status.thumbnail) ? item.status.thumbnail : null;
    const short = item.status.short && existsSync(item.status.short) ? item.status.short : null;
    const results = await publish({ deskUrl, api: profile.api, headers, runId: item.runId, videoFile: video, thumbnailFile: thumbnail, runDir: item.dir, shortFile: short, chapters: item.status.chapters || [], fetchImpl });
    const before = readJson<Published>(join(item.dir, "published.json"));
    const marketing = results.find((result) => result.platform === "marketing");
    const marketingTries = (before?.marketingTries || 0) + (marketing && !marketing.ok ? 1 : 0);
    // Keep the earlier upload links when this check only retried the Marketing Agent.
    const kept = (before?.results || []).filter((old) => old.ok && old.url && !results.some((result) => result.platform === old.platform && result.ok));
    const merged = [...results.map((result) => kept.find((old) => old.platform === result.platform) || result), ...kept.filter((old) => !results.some((result) => result.platform === old.platform))];
    writeJson(join(item.dir, "published.json"), { at: now, final: publishFinal(merged, marketingTries), marketingTries, results: merged } satisfies Published);
    messages.push(`${profile.name} ${item.runId}: ` + results.map((result) => `${result.platform} ${result.ok ? "done" : result.message}`).join("; "));
  }
  return messages.join(" ");
}
