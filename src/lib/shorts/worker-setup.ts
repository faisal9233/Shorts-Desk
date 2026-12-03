import { spawnSync } from "child_process";
import { findEspeakBinary } from "./espeak-path";
import { normalizeWorkerToken } from "./env-file";
import { BLENDER_53, inspectStudioTools } from "./studio-tools";

export type ToolReport = {
  ffmpeg: boolean;
  ffprobe: boolean;
  espeak: boolean;
  piper: boolean;
  blender: boolean;
  python: string | null;
};

export function validateDeskUrl(value: string) {
  const trimmed = value.trim();
  let url: URL;
  try {
    url = new URL(trimmed);
  } catch {
    return { ok: false as const, message: "The dashboard address is not a URL. Use the https address Render shows for the service." };
  }
  if (url.username || url.password) return { ok: false as const, message: "Do not put a token in the dashboard address." };
  if (url.search || url.hash) return { ok: false as const, message: "Use the site address only, without a query or a token." };
  if (url.protocol !== "https:") return { ok: false as const, message: "The hosted dashboard must use https so the worker token is not sent in the clear." };
  if (url.pathname !== "/" && url.pathname !== "") {
    return { ok: false as const, message: "Use the service address only, such as https://your-service.onrender.com, with no page path." };
  }
  return { ok: true as const, url: url.origin };
}

export function localTools(): ToolReport {
  const python = firstCommand([
    [process.env.SHORTS_PYTHON, ["--version"]],
    ["py", ["-3", "--version"]],
    ["python", ["--version"]],
    ["python3", ["--version"]],
  ]);
  const studio = inspectStudioTools();
  return {
    ffmpeg: studio.ffmpeg,
    ffprobe: studio.ffprobe,
    espeak: Boolean(findEspeakBinary()),
    piper: studio.piperReady,
    blender: studio.blender,
    python,
  };
}

export function toolGaps(tools: ToolReport) {
  const gaps: string[] = [];
  if (!tools.ffmpeg) gaps.push("FFmpeg is not on PATH.");
  if (!tools.ffprobe) gaps.push("ffprobe is not on PATH. It is installed with FFmpeg.");
  if (!tools.piper) gaps.push("Piper with the free en_US-lessac-medium female voice was not found. The worker downloads it into tools\\piper and data\\voices.");
  if (!tools.blender) gaps.push(`Blender 5.3 was not found at ${BLENDER_53}.`);
  if (!tools.python) gaps.push("Python 3 is not on PATH.");
  return gaps;
}

export function redactSecret(message: string, secret: string) {
  if (!secret) return message;
  return message.split(secret).join("[redacted]");
}

export async function checkWorkerConnection(input: {
  deskUrl: string;
  token: string;
  label?: string;
  ffmpeg: boolean;
  espeak: boolean;
  fetchImpl?: typeof fetch;
}) {
  const validated = validateDeskUrl(input.deskUrl);
  if (!validated.ok) return validated;
  const token = normalizeWorkerToken(input.token, { allowAssignment: true });
  if (token.length < 16) {
    return { ok: false as const, message: "WORKER_TOKEN is missing or shorter than 16 characters. Copy the Render value named WORKER_TOKEN." };
  }
  const fetchImpl = input.fetchImpl || fetch;
  let last = "The hosted desk could not be reached.";
  for (let attempt = 1; attempt <= 4; attempt += 1) {
    try {
      const response = await fetchImpl(`${validated.url}/api/worker/heartbeat`, {
        method: "POST",
        headers: { authorization: `Bearer ${token}`, "content-type": "application/json" },
        body: JSON.stringify({ label: input.label || "windows-laptop", ffmpeg: input.ffmpeg, espeak: input.espeak }),
      });
      if (response.status === 401 || response.status === 403) {
        const body = (await response.text().catch(() => "")).slice(0, 500);
        if (body.includes("The worker token was not accepted.")) {
          return {
            ok: false as const,
            message: "The hosted desk rejected WORKER_TOKEN. Copy the Render value named WORKER_TOKEN. DASHBOARD_TOKEN and TOKEN_SECRET are different values. Nothing was printed.",
          };
        }
        return { ok: false as const, message: "That address did not reach the Shorts Desk worker check. DESK_URL must be the https service address, with no page path." };
      }
      if (response.ok) return { ok: true as const, message: "The laptop worker reached the hosted dashboard over https.", url: validated.url };
      if (response.status === 502 || response.status === 503 || response.status === 504) {
        last = "The hosted desk is waking from sleep. The check will retry.";
        await delay(5000);
        continue;
      }
      return { ok: false as const, message: `The dashboard returned status ${response.status}. The worker token was not printed.` };
    } catch (error) {
      const reason = error instanceof Error ? error.message : "network error";
      last = redactSecret(`The hosted desk could not be reached. ${reason}`, token);
      await delay(2000);
    }
  }
  return { ok: false as const, message: last };
}

export function workerEnv(input: { template: string; existing: string | null; deskUrl: string; token: string; python: string | null }) {
  const values = { ...parseLoose(input.template), ...parseLoose(input.existing || "") };
  values.DESK_URL = input.deskUrl;
  values.WORKER_TOKEN = normalizeWorkerToken(input.token, { allowAssignment: true });
  values.WORKER_LABEL = values.WORKER_LABEL || "windows-laptop";
  values.WORKER_LOOP = "1";
  values.SHORTS_RUNTIME = "";
  if (input.python) values.SHORTS_PYTHON = input.python;
  return values;
}

function parseLoose(text: string) {
  const values: Record<string, string> = {};
  for (const raw of text.split(/\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith("#") || !line.includes("=")) continue;
    const body = line.startsWith("export ") ? line.slice(7).trim() : line;
    const eq = body.indexOf("=");
    if (eq <= 0) continue;
    values[body.slice(0, eq).trim()] = body.slice(eq + 1).trim().replace(/^["']|["']$/g, "");
  }
  return values;
}

function firstCommand(candidates: Array<[string | undefined, string[]]>) {
  for (const [bin, args] of candidates) {
    if (!bin) continue;
    if (commandOk(bin, args)) return bin === "py" ? "py -3" : bin;
  }
  return null;
}

function commandOk(bin: string, args: string[]) {
  if (bin === "py -3") return commandOk("py", ["-3", ...args.filter((arg) => arg !== "-3")]);
  const result = spawnSync(bin, args, { encoding: "utf8", windowsHide: true });
  return !result.error && result.status === 0;
}

function delay(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}
