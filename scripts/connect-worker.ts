import { readFileSync } from "fs";
import { createInterface } from "readline";
import { Writable } from "stream";
import { normalizeWorkerToken, parseEnv, serializeEnv, writeEnvFile } from "../src/lib/shorts/env-file";
import { checkWorkerConnection, localTools, toolGaps, validateDeskUrl, workerEnv } from "../src/lib/shorts/worker-setup";

const envPath = ".env";
const examplePath = ".env.example";

async function main() {
  const tools = localTools();
  console.log(`FFmpeg: ${tools.ffmpeg ? "found" : "missing"}`);
  console.log(`ffprobe: ${tools.ffprobe ? "found" : "missing"}`);
  console.log(`eSpeak NG: ${tools.espeak ? "found" : "missing"}`);
  console.log(`Python: ${tools.python ? `found (${tools.python})` : "missing"}`);
  const gaps = toolGaps(tools);
  if (gaps.length) {
    console.log("");
    for (const gap of gaps) console.log(gap);
    console.log("");
    console.log("Install the missing free tools, open a new PowerShell window, and run this command again:");
    console.log("  winget install --id Gyan.FFmpeg -e");
    console.log("  winget install --id eSpeak-NG.eSpeak-NG -e");
    console.log("  winget install --id Python.Python.3.12 -e");
    console.log("If winget cannot find eSpeak NG, use the Windows installer from https://github.com/espeak-ng/espeak-ng/releases");
    process.exitCode = 1;
    return;
  }

  const template = readFileSync(examplePath, "utf8");
  const existing = readOptional(envPath);
  const current = { ...parseEnv(template), ...parseEnv(existing || "") };
  let validated = validateDeskUrl(current.DESK_URL || "");
  if (!validated.ok) {
    if ((current.DESK_URL || "").trim()) console.log(validated.message);
    const deskUrl = await askValue("Render service address (https://....onrender.com). Do not paste it into chat: ");
    validated = validateDeskUrl(deskUrl);
  }
  if (!validated.ok) {
    console.log(validated.message);
    process.exitCode = 1;
    return;
  }
  const token = normalizeWorkerToken(await askHidden("WORKER_TOKEN from the Render Environment page. Typing stays hidden: "), { allowAssignment: true });
  const values = workerEnv({ template, existing, deskUrl: validated.url, token, python: tools.python });
  writeEnvFile(envPath, serializeEnv(values, template));
  console.log("Saved .env on this computer. It is gitignored and was not printed.");
  const check = await checkWorkerConnection({
    deskUrl: validated.url,
    token,
    label: values.WORKER_LABEL,
    ffmpeg: tools.ffmpeg,
    espeak: tools.espeak,
  });
  console.log(check.message);
  if (!check.ok) process.exitCode = 1;
}

function readOptional(path: string) {
  try {
    return readFileSync(path, "utf8");
  } catch {
    return null;
  }
}

function askValue(prompt: string) {
  const rl = createInterface({ input: process.stdin, output: process.stdout });
  return new Promise<string>((resolve) => {
    rl.question(prompt, (answer) => {
      rl.close();
      resolve(answer.trim());
    });
  });
}

function askHidden(prompt: string) {
  return new Promise<string>((resolve) => {
    let muted = false;
    const output = new Writable({
      write(chunk, _encoding, callback) {
        if (!muted) process.stdout.write(chunk);
        callback();
      },
    });
    const rl = createInterface({ input: process.stdin, output, terminal: true });
    rl.question(prompt, (answer) => {
      rl.close();
      process.stdout.write("\n");
      resolve(answer);
    });
    muted = true;
  });
}

main().catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : "The worker setup stopped.");
  process.exitCode = 1;
});
