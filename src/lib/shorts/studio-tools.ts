import { spawnSync } from "child_process";
import { existsSync, statSync } from "fs";
import { join } from "path";

export const LESSAC_ID = "en_US-lessac-medium";
export const LESSAC_BYTES = 63_201_294;
export const BLENDER_53 = "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe";

export type StudioTools = {
  ffmpeg: boolean;
  ffprobe: boolean;
  piperPath: string | null;
  voiceReady: boolean;
  voiceId: string | null;
  piperReady: boolean;
  piperDetail: string;
  blenderPath: string | null;
  blender: boolean;
  blenderDetail: string;
};

export function inspectStudioTools(root = process.cwd(), env?: { SHORTS_PIPER?: string; SHORTS_BLENDER?: string }, voiceBytes = LESSAC_BYTES): StudioTools {
  const piperPath = findPiper(root, env);
  const voiceReady = lessacInstalled(root, voiceBytes);
  const blenderPath = findBlender53(env);
  const piperReady = Boolean(piperPath) && voiceReady;
  return {
    ffmpeg: commandOk("ffmpeg", ["-version"]),
    ffprobe: commandOk("ffprobe", ["-version"]),
    piperPath,
    voiceReady,
    voiceId: voiceReady ? LESSAC_ID : null,
    piperReady,
    piperDetail: piperDetail(piperPath, voiceReady),
    blenderPath,
    blender: Boolean(blenderPath),
    blenderDetail: blenderPath ? `Blender 5.3 is at ${blenderPath}.` : `Blender 5.3 was not found at ${BLENDER_53}.`,
  };
}

export function lessacInstalled(root: string, expectedBytes = LESSAC_BYTES) {
  const folder = join(root, "data", "voices");
  const onnx = join(folder, `${LESSAC_ID}.onnx`);
  const config = join(folder, `${LESSAC_ID}.onnx.json`);
  if (!existsSync(onnx) || !existsSync(config)) return false;
  try {
    return statSync(onnx).size === expectedBytes && statSync(config).size > 0;
  } catch {
    return false;
  }
}

export function findPiper(root: string, env?: { SHORTS_PIPER?: string }) {
  const candidates = [
    env?.SHORTS_PIPER ?? process.env.SHORTS_PIPER,
    join(root, "tools", "piper", "piper.exe"),
    join(root, "tools", "piper", "piper"),
    join(root, "tools", "piper", "piper", "piper.exe"),
    join(root, "tools", "piper", "piper", "piper"),
  ].filter((value): value is string => Boolean(value));
  for (const candidate of candidates) {
    if (existsSync(candidate) && commandOk(candidate, ["--version"])) return candidate;
  }
  for (const name of ["piper", "piper.exe"]) {
    if (commandOk(name, ["--version"])) return name;
  }
  return null;
}

export function findBlender53(env?: { SHORTS_BLENDER?: string }) {
  const override = env?.SHORTS_BLENDER ?? process.env.SHORTS_BLENDER;
  if (override && override.includes("Blender 5.3") && existsSync(override) && fileHasBody(override)) return override;
  if (existsSync(BLENDER_53) && fileHasBody(BLENDER_53)) return BLENDER_53;
  return null;
}

export function applyStudioEnv(tools: StudioTools, root: string) {
  if (tools.piperPath && (tools.piperPath.includes("/") || tools.piperPath.includes("\\"))) process.env.SHORTS_PIPER = tools.piperPath;
  if (tools.blenderPath) process.env.SHORTS_BLENDER = tools.blenderPath;
  if (tools.voiceReady) process.env.SHORTS_VOICE_DIR = join(root, "data", "voices");
}

function piperDetail(piperPath: string | null, voiceReady: boolean) {
  if (piperPath && voiceReady) return `Piper at ${piperPath} with ${LESSAC_ID}, the free US English female Lessac voice.`;
  if (!piperPath) return "Piper was not found in tools\\piper or on PATH.";
  return `${LESSAC_ID} is missing or is not the published ${LESSAC_BYTES}-byte voice file.`;
}

function fileHasBody(path: string) {
  try {
    return statSync(path).size > 0;
  } catch {
    return false;
  }
}

function commandOk(bin: string, args: string[]) {
  const result = spawnSync(bin, args, { encoding: "utf8", windowsHide: true, timeout: 15_000 });
  return !result.error && result.status === 0;
}
