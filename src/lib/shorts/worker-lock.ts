import { closeSync, constants, mkdirSync, openSync, readFileSync, unlinkSync, writeSync } from "fs";
import { dirname } from "path";

export type WorkerLock = { path: string; release: () => void };

export function acquireWorkerLock(path: string): WorkerLock | { busy: true } {
  mkdirSync(dirname(path), { recursive: true });
  for (let attempt = 0; attempt < 3; attempt += 1) {
    try {
      const fd = openSync(path, constants.O_CREAT | constants.O_EXCL | constants.O_WRONLY, 0o600);
      writeSync(fd, String(process.pid));
      closeSync(fd);
      let released = false;
      return {
        path,
        release() {
          if (released) return;
          released = true;
          try {
            if (readFileSync(path, "utf8").trim() === String(process.pid)) unlinkSync(path);
          } catch {
            return;
          }
        },
      };
    } catch (error) {
      const code = (error as NodeJS.ErrnoException).code;
      if (code !== "EEXIST") throw error;
      const owner = readOwner(path);
      if (owner && processAlive(owner)) return { busy: true };
      try {
        unlinkSync(path);
      } catch {
        return { busy: true };
      }
    }
  }
  return { busy: true };
}

function readOwner(path: string) {
  try {
    const pid = Number(readFileSync(path, "utf8").trim());
    return Number.isInteger(pid) && pid > 0 ? pid : null;
  } catch {
    return null;
  }
}

function processAlive(pid: number) {
  try {
    process.kill(pid, 0);
    return true;
  } catch (error) {
    return (error as NodeJS.ErrnoException).code === "EPERM";
  }
}
