import { spawnSync } from "child_process";
import { createHash } from "crypto";
import { cpSync, createReadStream, createWriteStream, existsSync, mkdirSync, readdirSync, renameSync, rmSync, statSync } from "fs";
import { dirname, join } from "path";
import { Readable } from "stream";
import type { ReadableStream as WebReadableStream } from "stream/web";
import { pipeline } from "stream/promises";
import { applyStudioEnv, inspectStudioTools, LESSAC_BYTES, LESSAC_ID, type StudioTools } from "./studio-tools";

const PIPER_ZIP = "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_windows_amd64.zip";
const VOICE_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium";
const HINDI_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN";

/**
 * The Hindi Piper voices for the kids studio. Licence: CC BY-NC-SA 4.0 (non-commercial),
 * see each voice's MODEL_CARD. Each is about 64 MB, so they are downloaded only when
 * KIDS_HINDI_VOICE_DOWNLOAD=1 is set; size and SHA-256 are checked before use.
 */
export const HINDI_VOICES = [
  { id: "hi_IN-priyamvada-medium", speaker: "priyamvada", bytes: 63516050, sha256: "aa63bcf2cd493b55a450f280e23cf77f03afc9af7015e6e5acd43b652f166c88" },
  { id: "hi_IN-pratham-medium", speaker: "pratham", bytes: 63516050, sha256: "169964b0871667f6793416d4b35e97357a68ba1ad01df8580c28048989ee7693" },
] as const;
export const HINDI_VOICE_LICENSE = "CC BY-NC-SA 4.0 (non-commercial)";

export async function ensureWindowsStudio(root: string): Promise<StudioTools> {
  if (process.platform === "win32") {
    try {
      await installPiperWindows(root);
      await installLessac(root);
      await installHindiVoices(root);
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

export async function installHindiVoices(root: string, allowed = process.env.KIDS_HINDI_VOICE_DOWNLOAD === "1") {
  const folder = join(root, "data", "voices");
  const missing = HINDI_VOICES.filter((voice) => !existsSync(join(folder, `${voice.id}.onnx`)) || statSync(join(folder, `${voice.id}.onnx`)).size !== voice.bytes || !existsSync(join(folder, `${voice.id}.onnx.json`)));
  if (!missing.length) return { installed: true, message: `Hindi voices ready (${HINDI_VOICE_LICENSE}).` };
  if (!allowed) {
    const message = `The Hindi narration voices are not installed. Set KIDS_HINDI_VOICE_DOWNLOAD=1 to download ${missing.length} free Piper voice(s), about 64 MB each, licence ${HINDI_VOICE_LICENSE}.`;
    console.log(message);
    return { installed: false, message };
  }
  mkdirSync(folder, { recursive: true });
  for (const voice of missing) {
    const onnx = join(folder, `${voice.id}.onnx`);
    const config = `${onnx}.json`;
    const base = `${HINDI_BASE}/${voice.speaker}/medium/${voice.id}`;
    const partial = `${onnx}.partial`;
    const configPartial = `${config}.partial`;
    await downloadFile(`${base}.onnx`, partial);
    if (!existsSync(partial) || statSync(partial).size !== voice.bytes || (await sha256(partial)) !== voice.sha256) {
      rmSync(partial, { force: true });
      throw new Error(`${voice.id} did not match its published size and checksum. It was not installed.`);
    }
    await downloadFile(`${base}.onnx.json`, configPartial);
    if (!existsSync(configPartial) || statSync(configPartial).size === 0) {
      rmSync(partial, { force: true });
      rmSync(configPartial, { force: true });
      throw new Error(`${voice.id}.onnx.json could not be downloaded. The voice was not installed.`);
    }
    renameSync(partial, onnx);
    renameSync(configPartial, config);
  }
  return { installed: true, message: `Hindi voices installed (${HINDI_VOICE_LICENSE}).` };
}

async function sha256(file: string) {
  const hash = createHash("sha256");
  await pipeline(createReadStream(file), hash);
  return hash.digest("hex");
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
