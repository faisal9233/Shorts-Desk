import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { getStore, mediaDir } from "@/lib/shorts/runtime";
import { acceptWorkerResult, workerAuthorized, type WorkerResult } from "@/lib/shorts/worker-link";

const sceneSchema = z.object({
  kicker: z.string().max(80),
  heading: z.string().max(180),
  body: z.string().max(800),
  narration: z.string().max(800),
  visual: z.string().max(40).optional(),
  stage: z.number().int().min(0).max(8).optional(),
});

const bodySchema = z.object({
  jobId: z.string().min(8).max(80),
  ok: z.boolean(),
  message: z.string().max(500),
  videoId: z.string().min(8).max(80).optional(),
  title: z.string().max(140).optional(),
  topic: z.string().max(180).optional(),
  angle: z.string().max(40).optional(),
  script: z.string().max(8000).optional(),
  description: z.string().max(5000).optional(),
  tags: z.array(z.string().max(40)).max(12).optional(),
  scenes: z.array(sceneSchema).max(8).optional(),
  quality: z
    .object({
      passed: z.boolean(),
      summary: z.string().max(500),
      blockedPublish: z.boolean(),
      checks: z
        .array(z.object({ id: z.string().max(40), label: z.string().max(80), passed: z.boolean(), detail: z.string().max(300) }))
        .max(20),
    })
    .optional(),
  durationSec: z.number().min(0).max(180).optional(),
  width: z.number().int().min(0).max(8000).optional(),
  height: z.number().int().min(0).max(8000).optional(),
  thumbnailBase64: z.string().max(250_000).optional(),
  videoBase64: z.string().max(4_000_000).optional(),
  captionsText: z.string().max(100_000).optional(),
});

export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  }
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "The worker report was not accepted." }, 400);
  const saved = acceptWorkerResult(getStore(), mediaDir(), parsed.data as WorkerResult);
  return deskJson(saved, saved.ok ? 200 : 422);
}
