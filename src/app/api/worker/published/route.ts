import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { workerAuthorized } from "@/lib/shorts/worker-link";
import { recordWorkerUpload } from "@/lib/shorts/worker-publish";

const bodySchema = z.object({
  videoId: z.string().min(8).max(80),
  ok: z.boolean(),
  youtubeVideoId: z.string().max(40).optional(),
  url: z.string().max(200).optional(),
  error: z.string().max(500).optional(),
  quota: z.boolean().optional(),
});

export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  }
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "The upload report could not be read." }, 400);
  return deskJson(recordWorkerUpload(getStore(), parsed.data));
}
