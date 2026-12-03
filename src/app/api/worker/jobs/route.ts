import { deskJson } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { reopenGenerationCaps } from "@/lib/shorts/generation-cap";
import { workerAuthorized } from "@/lib/shorts/worker-link";

export async function GET(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  }
  const store = getStore();
  reopenGenerationCaps(store);
  const job = store.claimNextTopic();
  return deskJson({ ok: true, jobs: job ? [job] : [] });
}
