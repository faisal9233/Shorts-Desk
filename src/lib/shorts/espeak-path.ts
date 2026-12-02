import { spawnSync } from "child_process";
import { existsSync, readdirSync } from "fs";
import { join } from "path";

export function findEspeakBinary() {
  const located = spawnSync(process.platform === "win32" ? "where" : "which", ["espeak-ng"], {
    encoding: "utf8",
    windowsHide: true,
  });
  if (located.status === 0) {
    const line = located.stdout
      .split(/\r?\n/)
      .map((item) => item.trim())
      .find(Boolean);
    if (line && existsSync(line)) return line;
  }
  const candidates: string[] = [];
  if (process.platform === "win32") {
    for (const root of [process.env.ProgramW6432, process.env.ProgramFiles, process.env["ProgramFiles(x86)"]]) {
      if (root) candidates.push(join(root, "eSpeak NG", "espeak-ng.exe"));
    }
    const local = process.env.LOCALAPPDATA;
    if (local) {
      const packages = join(local, "Microsoft", "WinGet", "Packages");
      if (existsSync(packages)) {
        for (const entry of readdirSync(packages)) {
          if (!entry.startsWith("eSpeak-NG.eSpeak-NG")) continue;
          candidates.push(join(packages, entry, "espeak-ng.exe"));
          candidates.push(join(packages, entry, "eSpeak NG", "espeak-ng.exe"));
        }
      }
    }
  } else {
    candidates.push("/usr/bin/espeak-ng", "/usr/local/bin/espeak-ng");
  }
  return candidates.find((path) => existsSync(path)) || null;
}
