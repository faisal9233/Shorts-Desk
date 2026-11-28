import { pythonEngine } from "./lib/shorts/engine";
import { getStore, mediaDir } from "./lib/shorts/runtime";
import { runDueJobs } from "./lib/shorts/scheduler";

async function main() {
  const result = await runDueJobs(getStore(), pythonEngine(), mediaDir());
  console.log(result.message);
  if (!result.ran) process.exitCode = 0;
}

main().catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : "The worker stopped.");
  process.exitCode = 1;
});
