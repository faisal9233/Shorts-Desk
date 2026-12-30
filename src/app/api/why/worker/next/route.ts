import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { workerAuthorized } from "@/lib/shorts/worker-link";
import { WHY_RESET_ID } from "@/lib/studio/studio-runner";
import { whyLaptopNext, withWhy } from "@/lib/why/engine";

const LaptopRun = z.object({
  runId: z.string().regex(/^[\w-]{1,80}$/),
  day: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  topicNo: z.number().int().positive(),
  state: z.enum(["rendering", "made", "published", "failed"]),
  title: z.string().max(200).optional(),
  youtubeUrl: z.string().url().max(400).optional(),
  facebookUrl: z.string().url().max(400).optional(),
  shortUrl: z.string().url().max(400).optional(),
  seconds: z.number().nonnegative().optional(),
});

const Ask = z.object({ busy: z.boolean(), runs: z.array(LaptopRun).max(40), resetAck: z.string().max(80).optional() }).passthrough();

/** Dunya Ki Sair: the laptop reports the runs it keeps (the desk takes back any it forgot) and, when free, gets today's job. */
export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  const parsed = Ask.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "The request was not in the expected shape." }, 400);
  // A laptop that has not done the fresh start may still hold the old test videos: never take them back.
  const runs = parsed.data.resetAck === WHY_RESET_ID ? parsed.data.runs : [];
  const result = withWhy((db) => whyLaptopNext(db, { busy: parsed.data.busy, runs }));
  return deskJson({ ok: true, ...result });
}
