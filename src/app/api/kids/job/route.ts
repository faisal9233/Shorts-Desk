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
  frames: z.number().int().min(1).max(14400).optional(),
  validationOk: z.boolean().optional(),
  outputPath: z.string().max(500).optional(),
  quality: z.enum(["final", "draft", "preview"]).optional(),
  stages: z.partialRecord(
    z.enum(["story", "narration", "subtitles", "music", "render", "assemble", "validate"]),
    z.object({ status: z.enum(["pending", "running", "done", "failed"]), detail: z.string().max(600).optional() }),
  ).optional(),
  voice: z.object({ engine: z.string().max(20), license: z.string().max(120), commercialUse: z.boolean() }).optional(),
  checks: z.array(z.object({ name: z.string().max(60), ok: z.boolean(), detail: z.string().max(300) })).max(40).optional(),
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
