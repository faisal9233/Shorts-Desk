import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { ensureTodayEpisode, recordKidsReport, todayJob } from "@/lib/shorts/kids/service";
import { workerAuthorized } from "@/lib/shorts/worker-link";

const reportSchema = z.object({
  id: z.string().min(1).max(120),
  status: z.enum(["rendering", "complete", "blocked", "noted"]),
  framesDone: z.number().int().min(0).max(20000),
  message: z.string().max(4000),
  testedOnWindows: z.boolean(),
  pictureSeconds: z.number().min(0).max(1000).optional(),
  audioSeconds: z.number().min(0).max(1000).optional(),
  workerCommit: z.string().regex(/^[0-9a-f]{7,40}$/i).optional(),
  diagnostic: z.object({
    testedOnWindows: z.boolean(),
    readyToRender: z.boolean(),
    checks: z.array(z.object({
      name: z.string().max(40),
      status: z.enum(["pass", "fail", "not_tested"]),
      detail: z.string().max(400),
    })).max(20),
  }).optional(),
});

export async function GET(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  }
  ensureTodayEpisode();
  const job = todayJob();
  return deskJson({ ok: true, episode: job?.episode ?? null, upload: false });
}

export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  }
  const parsed = reportSchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "The kids report was not accepted." }, 400);
  const saved = recordKidsReport(parsed.data);
  return deskJson({ ok: saved.accepted, message: saved.message, upload: false });
}
