import { spawnSync } from "child_process";
import { statfsSync } from "fs";
import { findEspeakBinary } from "./espeak-path";
import type { AgentTask } from "./types";

export type ToolHealth = {
  name: string;
  installed: boolean;
  detail: string;
  required: boolean;
};

export function toolHealth(): ToolHealth[] {
  return [
    command("FFmpeg", "ffmpeg", ["-version"], true),
    command("ffprobe", "ffprobe", ["-version"], true),
    espeakHealth(),
    command("Ollama", "ollama", ["--version"], false),
    command("Piper", "piper", ["--version"], false),
  ];
}

export function diskUsage(path = process.cwd()) {
  const stat = statfsSync(path);
  const total = stat.blocks * stat.bsize;
  const free = stat.bavail * stat.bsize;
  return {
    totalBytes: total,
    freeBytes: free,
    usedBytes: total - free,
    usedRatio: total ? (total - free) / total : 0,
  };
}

export function monitorSnapshot(input: { tasks: AgentTask[]; queueWaiting: number; rendering: number; uploadsArmed: boolean }) {
  const tools = toolHealth();
  const succeeded = input.tasks.filter((task) => task.success);
  const failed = input.tasks.filter((task) => !task.success);
  const lastSuccess = succeeded[0] || null;
  const lastFailure = failed[0] || null;
  const requiredDown = tools.filter((tool) => tool.required && !tool.installed);
  return {
    agentHealth: requiredDown.length ? "degraded" : "ready",
    workerStatus: requiredDown.length ? "missing required local tools" : "local tools available",
    queueWaiting: input.queueWaiting,
    rendering: input.rendering,
    tools,
    disk: diskUsage(),
    ollama: tools.find((tool) => tool.name === "Ollama")?.installed ? "installed, no model was pulled" : "not installed",
    lastSuccess,
    lastFailure,
    uploadsArmed: input.uploadsArmed,
  };
}

function espeakHealth(): ToolHealth {
  const binary = findEspeakBinary();
  if (!binary) {
    return {
      name: "espeak-ng",
      installed: false,
      required: true,
      detail: "Not found on PATH or in C:\\Program Files\\eSpeak NG. Video is rendered on the laptop, not on this hosted page.",
    };
  }
  const version = spawnSync(binary, ["--version"], { encoding: "utf8", windowsHide: true });
  if (version.error || version.status !== 0) {
    return { name: "espeak-ng", installed: false, required: true, detail: `Found ${binary}, but it did not start.` };
  }
  const line = (version.stdout || version.stderr || "").split("\n")[0]?.trim() || "available";
  return { name: "espeak-ng", installed: true, required: true, detail: `${line}. Binary: ${binary}` };
}

function command(name: string, bin: string, args: string[], required: boolean): ToolHealth {
  const result = spawnSync(bin, args, { encoding: "utf8" });
  if (result.error || result.status !== 0) {
    return { name, installed: false, detail: required ? "Required for rendering. Not found on PATH." : "Not installed. Left out until the laptop hardware is checked.", required };
  }
  const line = (result.stdout || result.stderr || "").split("\n")[0]?.trim() || "available";
  return { name, installed: true, detail: line, required };
}
