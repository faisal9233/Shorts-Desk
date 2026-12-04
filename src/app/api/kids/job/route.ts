import { deskJson } from "@/lib/shorts/access";
import { todayJob } from "@/lib/shorts/kids/service";
import { workerAuthorized } from "@/lib/shorts/worker-link";

export async function GET(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  }
  return deskJson({ ok: true, episode: todayJob()?.episode ?? null, upload: false });
}
