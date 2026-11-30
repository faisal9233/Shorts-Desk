import { runWorkerSupervisor } from "./lib/shorts/worker-supervisor";

runWorkerSupervisor({ handleSignals: true }).catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : "The worker supervisor stopped.");
  process.exitCode = 1;
});
