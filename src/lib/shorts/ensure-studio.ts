import { spawnSync } from "child_process";
import { cpSync, createWriteStream, existsSync, mkdirSync, readdirSync, renameSync, rmSync, statSync } from "fs";
import { dirname, join } from "path";
import { Readable } from "stream";
import type { ReadableStream as WebReadableStream } from "stream/web";
import { pipeline } from "stream/promises";
import { applyStudioEnv, inspectStudioTools, LESSAC_BYTES, LESSAC_ID, type StudioTools } from "./studio-tools";

const PIPER_ZIP = "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_windows_amd64.zip";
const VOICE_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium";

export async function ensureWindowsStudio(root: string): Promise<StudioTools> {
  if (process.platform === "win32") {
    try {
      await installPiperWindows(root);
      await installLessac(root);
    } catch (error) {
      const reason = error instanceof Error ? error.message : "The free studio tools could not be downloaded.";
      console.log(`${reason} Queued jobs were left in place.`);
    }
  }
  const tools = inspectStudioTools(root);
  applyStudioEnv(tools, root);
  return tools;
}

async function installPiperWindows(root: string) {
  if (inspectStudioTools(root).piperPath) return;
  const tools = join(root, "tools");
  const unpack = join(tools, "piper-unpack");
  const zip = join(tools, "piper.zip");
  mkdirSync(tools, { recursive: true });
  await downloadFile(PIPER_ZIP, zip);
  rmSync(unpack, { recursive: true, force: true });
  const expanded = spawnSync(
    "powershell.exe",
    ["-NoProfile", "-NonInteractive", "-Command", "Expand-Archive -LiteralPath $env:SHORTS_PIPER_ZIP -DestinationPath $env:SHORTS_PIPER_UNPACK -Force"],
    { windowsHide: true, timeout: 120_000, env: { ...process.env, SHORTS_PIPER_ZIP: zip, SHORTS_PIPER_UNPACK: unpack } },
  );
  if (expanded.error || expanded.status !== 0) {
    rmSync(zip, { force: true });
    return;
  }
  const exe = findNamedFile(unpack, "piper.exe");
  if (!exe) {
    rmSync(zip, { force: true });
    rmSync(unpack, { recursive: true, force: true });
    return;
  }
  const dest = join(tools, "piper");
  rmSync(dest, { recursive: true, force: true });
  cpSync(dirname(exe), dest, { recursive: true });
  rmSync(zip, { force: true });
  rmSync(unpack, { recursive: true, force: true });
}

async function installLessac(root: string) {
  const folder = join(root, "data", "voices");
  const onnx = join(folder, `${LESSAC_ID}.onnx`);
  const config = join(folder, `${LESSAC_ID}.onnx.json`);
  if (existsSync(onnx) && existsSync(config) && statSync(onnx).size === LESSAC_BYTES && statSync(config).size > 0) return;
  mkdirSync(folder, { recursive: true });
  const partial = `${onnx}.partial`;
  const configPartial = `${config}.partial`;
  await downloadFile(`${VOICE_BASE}/${LESSAC_ID}.onnx`, partial);
  if (!existsSync(partial) || statSync(partial).size !== LESSAC_BYTES) {
    rmSync(partial, { force: true });
    return;
  }
  await downloadFile(`${VOICE_BASE}/${LESSAC_ID}.onnx.json`, configPartial);
  if (!existsSync(configPartial) || statSync(configPartial).size === 0) {
    rmSync(partial, { force: true });
    rmSync(configPartial, { force: true });
    return;
  }
  renameSync(partial, onnx);
  renameSync(configPartial, config);
}

async function downloadFile(url: string, destination: string) {
  mkdirSync(dirname(destination), { recursive: true });
  const response = await fetch(url);
  if (!response.ok || !response.body) throw new Error(`Download failed (${response.status}).`);
  await pipeline(Readable.fromWeb(response.body as WebReadableStream), createWriteStream(destination));
}

function findNamedFile(root: string, name: string): string | null {
  for (const entry of readdirSync(root, { withFileTypes: true })) {
    const path = join(root, entry.name);
    if (entry.isDirectory()) {
      const found = findNamedFile(path, name);
      if (found) return found;
    } else if (entry.name.toLowerCase() === name.toLowerCase()) return path;
  }
  return null;
}
