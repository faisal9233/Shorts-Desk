import { join } from "path";
import { loadEnvFile } from "./lib/shorts/env-file";
import { runWorkerSupervisor } from "./lib/shorts/worker-supervisor";

const root = process.env.SHORTS_DESK_ROOT || process.cwd();
if (root !== process.cwd()) process.chdir(root);
loadEnvFile(join(root, ".env"));

runWorkerSupervisor({ handleSignals: true, cwd: root }).catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : "The worker supervisor stopped.");
  process.exitCode = 1;
});
