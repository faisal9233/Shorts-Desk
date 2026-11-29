import { deskJson, guardAction, guardRead } from "@/lib/shorts/access";
import { describeDailyRun, startDailyRun } from "@/lib/shorts/daily";

export async function GET(request: Request) {
  const access = await guardRead(request);
  if (access instanceof Response) return access;
  return deskJson({ ok: true, run: describeDailyRun(access.store) });
}

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const started = startDailyRun(access.store);
  if (!started.ok) return deskJson(started, 422);
  return deskJson({ ...started, run: describeDailyRun(access.store) });
}
