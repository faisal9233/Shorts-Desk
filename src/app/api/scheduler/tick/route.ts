import { deskJson, guardAction } from "@/lib/shorts/access";
import { pythonEngine } from "@/lib/shorts/engine";
import { beginRender, finishRender } from "@/lib/shorts/runtime";
import { runDueJobs } from "@/lib/shorts/scheduler";

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  if (!beginRender()) return deskJson({ ran: false, message: "A render is already running on this machine." }, 429);
  try {
    const result = await runDueJobs(access.store, pythonEngine(), access.media);
    return deskJson(result);
  } finally {
    finishRender();
  }
}
