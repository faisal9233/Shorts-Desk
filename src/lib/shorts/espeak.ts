import { spawnSync } from "child_process";
import { join } from "path";
import { findEspeakBinary } from "./espeak-path";

export { findEspeakBinary } from "./espeak-path";

export type EspeakReport = {
  ok: boolean;
  binary: string | null;
  voice: string | null;
  name: string | null;
  gender: string | null;
  detail: string;
};

export function inspectEspeak(root = process.cwd()): EspeakReport {
  const binary = findEspeakBinary();
  const python = (process.env.SHORTS_PYTHON || (process.platform === "win32" ? "py -3" : "python3")).split(/\s+/).filter(Boolean);
  const result = spawnSync(/*turbopackIgnore: true*/ python[0] || "python3", [...python.slice(1), "-m", "shorts_worker.voice"], {
    cwd: root,
    encoding: "utf8",
    windowsHide: true,
    env: { ...process.env, PYTHONPATH: join(root, "python") },
  });
  const parsed = parseReport(result.stdout);
  if (parsed?.ok && parsed.gender === "F" && parsed.voice) {
    return {
      ok: true,
      binary: parsed.binary || binary,
      voice: parsed.voice,
      name: parsed.name || null,
      gender: "F",
      detail: parsed.detail || `Female English voice ${parsed.voice}.`,
    };
  }
  const reason = parsed?.error || result.stderr?.trim() || (binary ? `eSpeak NG is at ${binary}, but no female English voice could speak.` : "eSpeak NG was not found on PATH or in C:\\Program Files\\eSpeak NG.");
  return {
    ok: false,
    binary,
    voice: null,
    name: null,
    gender: parsed?.gender ?? null,
    detail: `${reason} Rendering stops until a female English voice is available. A male voice is not used.`.slice(0, 400),
  };
}

function parseReport(stdout: string) {
  const line = stdout
    .split(/\r?\n/)
    .map((item) => item.trim())
    .reverse()
    .find((item) => item.startsWith("{"));
  if (!line) return null;
  try {
    return JSON.parse(line) as { ok?: boolean; binary?: string; voice?: string; name?: string; gender?: string | null; detail?: string; error?: string };
  } catch {
    return null;
  }
}
