import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { workerAuthorized } from "@/lib/shorts/worker-link";

const bodySchema = z.object({
  label: z.string().min(1).max(80),
  ffmpeg: z.boolean(),
  espeak: z.boolean(),
});

export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  }
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "Heartbeat needs a label and tool flags." }, 400);
  const store = getStore();
  const now = new Date().toISOString();
  store.setSetting("worker_last_seen", now);
  store.setSetting("worker_label", parsed.data.label.slice(0, 80));
  store.setSetting("worker_ffmpeg", parsed.data.ffmpeg ? "true" : "false");
  store.setSetting("worker_espeak", parsed.data.espeak ? "true" : "false");
  return deskJson({ ok: true, message: "Heartbeat stored.", seenAt: now });
}
