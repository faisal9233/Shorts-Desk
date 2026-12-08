import { getStore } from "@/lib/shorts/runtime";
import { dashboardMode } from "@/lib/shorts/session";
import { deploymentHealth, workerLink } from "@/lib/shorts/worker-link";
import { kidsDeskStatus } from "@/lib/shorts/kids/service";

export async function GET() {
  const store = safeStore();
  let worker: "online" | "offline" | "unknown" = "unknown";
  let workerRevision: string | null = null;
  try {
    worker = workerLink(store?.setting("worker_last_seen") || null).state;
    workerRevision = store?.setting("worker_revision") || null;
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
      workerRevision,
      host: deployment.host,
      commit: deployment.commit,
      kids: kidsHealth(),
    },
    { headers: { "cache-control": "no-store" } },
  );
}

function safeStore() {
  try {
    return getStore();
  } catch {
    return null;
  }
}

function kidsHealth() {
  try {
    return kidsDeskStatus();
  } catch {
    return null;
  }
}
