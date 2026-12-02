import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { workerAuthorized } from "@/lib/shorts/worker-link";

const bodySchema = z.object({
  label: z.string().min(1).max(80),
  ffmpeg: z.boolean(),
  espeak: z.boolean(),
  espeakPath: z.string().max(300).optional(),
  espeakVoice: z.string().max(80).optional(),
  espeakGender: z.string().max(8).optional(),
  espeakDetail: z.string().max(400).optional(),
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
  const reportedFemale = parsed.data.espeak && parsed.data.espeakGender === "F" && Boolean(parsed.data.espeakVoice);
  const legacyReport = parsed.data.espeak && !parsed.data.espeakGender;
  store.setSetting("worker_espeak", reportedFemale || legacyReport ? "true" : "false");
  if (parsed.data.espeakPath) store.setSetting("worker_espeak_path", parsed.data.espeakPath.slice(0, 300));
  if (parsed.data.espeakVoice) store.setSetting("worker_espeak_voice", parsed.data.espeakVoice.slice(0, 80));
  if (parsed.data.espeakGender) store.setSetting("worker_espeak_gender", parsed.data.espeakGender.slice(0, 8));
  if (parsed.data.espeakDetail) store.setSetting("worker_espeak_detail", parsed.data.espeakDetail.slice(0, 400));
  return deskJson({ ok: true, message: "Heartbeat stored.", seenAt: now });
}
