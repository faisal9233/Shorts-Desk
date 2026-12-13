import { deskJson } from "@/lib/shorts/access";
import { workerAuthorized } from "@/lib/shorts/worker-link";
import { claimLaptopJob } from "@/lib/studio/engine";
import { withStudio } from "@/lib/studio/service";

/** The Windows laptop worker asks for today's video job. */
export async function GET(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  }
  const job = withStudio((db) => claimLaptopJob(db));
  return deskJson({ ok: true, job });
}
