import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { workerAuthorized } from "@/lib/shorts/worker-link";
import { claimLaptopJob, laptopNext, restoreLaptopRun } from "@/lib/studio/engine";
import { studioContext, withStudio } from "@/lib/studio/service";
import { STUDIO_RESET_ID } from "@/lib/studio/studio-runner";

const LaptopRun = z.object({
  runId: z.string().regex(/^[\w-]{1,80}$/),
  day: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  topicNo: z.number().int().positive(),
  state: z.enum(["rendering", "made", "published", "failed"]),
  youtubeUrl: z.string().url().max(400).optional(),
  facebookUrl: z.string().url().max(400).optional(),
  shortUrl: z.string().url().max(400).optional(),
  seconds: z.number().nonnegative().optional(),
});

const Ask = z.object({
  busy: z.boolean(),
  resetAck: z.string().max(80).optional(),
  runs: z.array(LaptopRun).max(40),
  restore: z
    .array(
      z.object({
        runId: z.string().regex(/^[\w-]{1,80}$/),
        day: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
        topic: z.object({ no: z.number().int().positive() }).passthrough(),
        script: z.any(),
        meta: z.any(),
        thumbnailSvg: z.string().max(200_000).optional(),
      }),
    )
    .max(10)
    .optional(),
});

function authorized(request: Request) {
  return workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN);
}

/** Older workers: hand over a job that is already waiting. */
export async function GET(request: Request) {
  if (!authorized(request)) return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  const job = withStudio((db) => claimLaptopJob(db));
  return deskJson({ ok: true, job });
}

/**
 * The laptop worker reports the runs it keeps, gets back any the desk forgot after a restart,
 * and, when it is free, gets today's video job (started automatically, one a day).
 */
export async function POST(request: Request) {
  if (!authorized(request)) return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  const parsed = Ask.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "The request was not in the expected shape." }, 400);
  const result = withStudio((db) => {
    const { env } = studioContext(db);
    // A laptop that has not done the latest fresh start may still hold old runs: never take them back.
    const current = parsed.data.resetAck === STUDIO_RESET_ID;
    const runs = current ? parsed.data.runs : [];
    const byId = new Map(runs.map((run) => [run.runId, run]));
    let restored = 0;
    for (const job of current ? parsed.data.restore || [] : []) {
      const laptop = byId.get(job.runId);
      if (laptop && restoreLaptopRun(db, env, job, laptop)) restored += 1;
    }
    return { restored, ...laptopNext(db, env, { busy: parsed.data.busy, runs }) };
  });
  return deskJson({ ok: true, ...result });
}
