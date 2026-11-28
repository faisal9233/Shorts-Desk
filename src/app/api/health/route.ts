import { getStore } from "@/lib/shorts/runtime";
import { dashboardMode } from "@/lib/shorts/session";
import { deploymentHealth, workerLink } from "@/lib/shorts/worker-link";

export async function GET() {
  let worker: "online" | "offline" | "unknown" = "unknown";
  try {
    worker = workerLink(getStore().setting("worker_last_seen") || null).state;
  } catch {
    worker = "unknown";
  }
  const deployment = deploymentHealth();
  return Response.json(
    {
      ok: true,
      service: "shorts-desk",
      persistence: dashboardMode() ? "ephemeral" : deployment.persistence,
      worker,
      host: deployment.host,
      commit: deployment.commit,
    },
    { headers: { "cache-control": "no-store" } },
  );
}
