import { spawnSync } from "child_process";
import { statfsSync } from "fs";
import { findEspeakBinary } from "./espeak-path";
import { inspectStudioTools, LESSAC_ID } from "./studio-tools";
import type { AgentTask } from "./types";

export type ToolHealth = {
  name: string;
  installed: boolean;
  detail: string;
  required: boolean;
};

export function toolHealth(root = process.cwd()): ToolHealth[] {
  const studio = inspectStudioTools(root);
  return [
    { name: "FFmpeg", installed: studio.ffmpeg, required: true, detail: studio.ffmpeg ? "ffmpeg -version started." : "Required for rendering. Not found on PATH." },
    { name: "ffprobe", installed: studio.ffprobe, required: true, detail: studio.ffprobe ? "ffprobe -version started." : "Required for rendering. Not found on PATH." },
    {
      name: "Piper",
      installed: studio.piperReady,
      required: true,
      detail: studio.piperDetail,
    },
    {
      name: "Blender",
      installed: studio.blender,
      required: true,
      detail: studio.blenderDetail,
    },
    espeakHealth(),
    command("Ollama", "ollama", ["--version"], false),
  ];
}

export type LaptopToolReport = {
  ffmpeg: string | null;
  ffprobe: string | null;
  piper: string | null;
  piperVoice: string | null;
  piperDetail: string | null;
  blender: string | null;
  blenderPath: string | null;
  espeak: string | null;
  espeakDetail: string | null;
};

export function hostedToolHealth(report: LaptopToolReport): ToolHealth[] {
  const piperReady = report.piper === "true" && report.piperVoice === LESSAC_ID;
  const blenderReady = report.blender === "true" && Boolean(report.blenderPath);
  return [
    flagTool("FFmpeg", report.ffmpeg === "true", true, report.ffmpeg === "true" ? "The laptop reported FFmpeg." : "The laptop has not reported FFmpeg."),
    flagTool("ffprobe", report.ffprobe === "true", true, report.ffprobe === "true" ? "The laptop reported ffprobe." : "The laptop has not reported ffprobe."),
    flagTool("Piper", piperReady, true, piperReady ? report.piperDetail || `The laptop reported ${LESSAC_ID}.` : report.piperDetail || "The laptop has not reported the Lessac female voice."),
    flagTool("Blender", blenderReady, true, blenderReady ? `The laptop reported Blender 5.3 at ${report.blenderPath}.` : "The laptop has not reported Blender 5.3."),
    flagTool("espeak-ng", false, false, report.espeakDetail || "Not used. Narration is the Piper Lessac female voice."),
    flagTool("Ollama", false, false, "Not required. No model is pulled."),
  ];
}

export function healthFromTools(tools: ToolHealth[]) {
  const requiredDown = tools.filter((tool) => tool.required && !tool.installed);
  return {
    agentHealth: requiredDown.length ? ("degraded" as const) : ("ready" as const),
    workerStatus: requiredDown.length ? "missing required local tools" : "local tools available",
  };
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
  const health = healthFromTools(tools);
  return {
    agentHealth: health.agentHealth,
    workerStatus: health.workerStatus,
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

function flagTool(name: string, installed: boolean, required: boolean, detail: string): ToolHealth {
  return { name, installed, required, detail };
}

function espeakHealth(): ToolHealth {
  const binary = findEspeakBinary();
  if (!binary) {
    return {
      name: "espeak-ng",
      installed: false,
      required: false,
      detail: "Not used. Narration is the Piper Lessac female voice.",
    };
  }
  return { name: "espeak-ng", installed: true, required: false, detail: `Present at ${binary}. Narration does not use it.` };
}

function command(name: string, bin: string, args: string[], required: boolean): ToolHealth {
  const result = spawnSync(bin, args, { encoding: "utf8" });
  if (result.error || result.status !== 0) {
    return { name, installed: false, detail: required ? "Required for rendering. Not found on PATH." : "Not installed. Left out until the laptop hardware is checked.", required };
  }
  const line = (result.stdout || result.stderr || "").split("\n")[0]?.trim() || "available";
  return { name, installed: true, detail: line, required };
}
