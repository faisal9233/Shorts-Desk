import { spawn } from "child_process";
import { existsSync, readFileSync, writeFileSync } from "fs";
import { join } from "path";

const SCRIPT = join("python", "shorts_worker", "kids", "render-episode.ps1");

export function kidsRenderPlan(platform: NodeJS.Platform, folder: string, alreadyRunning: boolean) {
  if (platform !== "win32") {
    return {
      spawn: false,
      busy: false,
      message: `Saved the episode in ${folder}. Blender was not started on this machine. The Windows worker renders missing frames there and does not upload.`,
    };
  }
  if (alreadyRunning) {
    return {
      spawn: false,
      busy: true,
      message: `The episode in ${folder} is already rendering. A second render was not started.`,
    };
  }
  return {
    spawn: true,
    busy: false,
    script: SCRIPT,
    args: ["-NoProfile", "-ExecutionPolicy", "Bypass", "-File", SCRIPT, "-EpisodeDir", folder],
    message: `Saved the episode in ${folder}. Blender 5.3 is rendering missing frames there and does not upload.`,
  };
}

function pidAlive(pid: number) {
  if (!Number.isInteger(pid) || pid <= 0) return false;
  try {
    process.kill(pid, 0);
    return true;
  } catch {
    return false;
  }
}

export function startLocalKidsRender(folder: string, platform: NodeJS.Platform = process.platform) {
  let alreadyRunning = false;
  for (const name of ["render.lock", "render.pid"]) {
    const pidPath = join(folder, name);
    if (!existsSync(pidPath)) continue;
    const pid = Number(readFileSync(pidPath, "utf8").trim());
    if (pidAlive(pid)) alreadyRunning = true;
  }
  const plan = kidsRenderPlan(platform, folder, alreadyRunning);
  if (!plan.spawn || !plan.args) return plan;
  const child = spawn("powershell.exe", plan.args, {
    cwd: process.cwd(),
    detached: true,
    stdio: "ignore",
    windowsHide: true,
  });
  const pidFile = join(folder, "render.pid");
  if (child.pid) writeFileSync(pidFile, String(child.pid));
  child.unref();
  return plan;
}
