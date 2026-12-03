import { spawn } from "child_process";
import { readFile } from "fs/promises";
import { join } from "path";
import type { MediaEngine, RenderResult } from "./pipeline";
import { parseSrtEnd } from "./quality";
import type { MediaProbe } from "./types";

export function pythonEngine(python = process.env.SHORTS_PYTHON || "python3"): MediaEngine {
  return {
    async render(spec, outDir) {
      const specPath = join(outDir, "spec.json");
      const { writeFile, mkdir } = await import("fs/promises");
      await mkdir(outDir, { recursive: true });
      await writeFile(specPath, JSON.stringify(spec));
      const pythonPath = join(process.cwd(), "python");
      const command = python.split(/\s+/).filter(Boolean);
      const outcome = await run(command[0] || "python3", [...command.slice(1), "-m", "shorts_worker.cli", "--spec", specPath, "--out", outDir], {
        PYTHONPATH: pythonPath,
      });
      try {
        const line = outcome.stdout.trim().split(/\r?\n/).filter(Boolean).at(-1) || "";
        const parsed = JSON.parse(line) as RenderResult;
        if (parsed.ok) {
          const srt = await readFile(parsed.captionsPath, "utf8");
          const timing = parseSrtEnd(srt);
          parsed.probe = { ...parsed.probe, captionCueCount: timing.cues, captionEndSec: timing.endSec };
        }
        return parsed;
      } catch {
        const detail = outcome.stderr
          .trim()
          .split(/\r?\n/)
          .filter(Boolean)
          .slice(-6)
          .join(" ");
        return { ok: false, error: detail || "The render worker did not return JSON.", tools: ["python"] };
      }
    },
  };
}

export function passingProbe(overrides: Partial<MediaProbe> = {}): MediaProbe {
  return {
    exists: true,
    playable: true,
    width: 1080,
    height: 1920,
    durationSec: 24,
    hasAudio: true,
    meanVolumeDb: -16,
    maxVolumeDb: -3,
    captionCueCount: 5,
    captionEndSec: 24,
    ...overrides,
  };
}

function run(command: string, args: string[], env: Record<string, string>) {
  return new Promise<{ code: number; stdout: string; stderr: string }>((resolve) => {
    const child = spawn(command, args, { env: { ...process.env, ...env } });
    let stdout = "";
    let stderr = "";
    child.stdout.setEncoding("utf8");
    child.stderr.setEncoding("utf8");
    child.stdout.on("data", (chunk) => {
      stdout += chunk;
    });
    child.stderr.on("data", (chunk) => {
      stderr += chunk;
    });
    child.on("close", (code) => resolve({ code: code ?? 1, stdout, stderr }));
    child.on("error", (error) => resolve({ code: 1, stdout, stderr: error.message }));
  });
}
