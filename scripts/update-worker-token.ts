import { readFileSync } from "fs";
import { normalizeWorkerToken, parseEnv, replaceEnvValue, writeEnvFile } from "../src/lib/shorts/env-file";
import { checkWorkerConnection, localTools, validateDeskUrl } from "../src/lib/shorts/worker-setup";

async function main() {
  const token = normalizeWorkerToken(process.env.SHORTS_WORKER_TOKEN_UPDATE || "", { allowAssignment: true });
  delete process.env.SHORTS_WORKER_TOKEN_UPDATE;
  if (token.length < 16) {
    console.log("WORKER_TOKEN was not changed. The entered value was missing or shorter than 16 characters.");
    console.log("Copy the Render value named WORKER_TOKEN. DASHBOARD_TOKEN and TOKEN_SECRET are different values.");
    process.exitCode = 1;
    return;
  }
  let existing = "";
  try {
    existing = readFileSync(".env", "utf8");
  } catch {
    console.log("No .env file was found in this folder. Run .\\scripts\\connect-worker.ps1 once so the service address can be saved.");
    process.exitCode = 1;
    return;
  }
  const current = parseEnv(existing);
  const validated = validateDeskUrl(current.DESK_URL || "");
  if (!validated.ok) {
    console.log(validated.message);
    console.log("WORKER_TOKEN was not changed.");
    process.exitCode = 1;
    return;
  }
  writeEnvFile(".env", replaceEnvValue(existing, "WORKER_TOKEN", token));
  console.log("Updated only WORKER_TOKEN in .env. The value was not printed.");
  const tools = localTools();
  const check = await checkWorkerConnection({
    deskUrl: validated.url,
    token,
    label: current.WORKER_LABEL || "windows-laptop",
    ffmpeg: tools.ffmpeg,
    espeak: tools.espeak,
  });
  console.log(check.message);
  if (!check.ok) {
    process.exitCode = 1;
    return;
  }
  console.log("Restart the background worker once so it reads the new value:");
  console.log("  powershell -ExecutionPolicy Bypass -File .\\scripts\\install-worker-startup.ps1 -Restart");
}

main().catch(() => {
  console.error("The token update stopped.");
  process.exitCode = 1;
});
