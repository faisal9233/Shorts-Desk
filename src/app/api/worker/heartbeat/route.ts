import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { parseOauthBackup } from "@/lib/shorts/oauth-backup";
import { routeMirror } from "@/lib/why/channel";
import { getStore } from "@/lib/shorts/runtime";
import { workerAuthorized } from "@/lib/shorts/worker-link";
import { FACEBOOK_SETTING, restoreFacebookMirror } from "@/lib/studio/facebook";
import { deskArm, restoreArm } from "@/lib/studio/arm-backup";

const bodySchema = z.object({
  label: z.string().min(1).max(80),
  ffmpeg: z.boolean(),
  ffprobe: z.boolean().optional(),
  piper: z.boolean().optional(),
  piperVoice: z.string().max(80).optional(),
  piperDetail: z.string().max(400).optional(),
  blender: z.boolean().optional(),
  blenderPath: z.string().max(300).optional(),
  espeak: z.boolean(),
  espeakPath: z.string().max(300).optional(),
  espeakVoice: z.string().max(80).optional(),
  espeakGender: z.string().max(8).optional(),
  espeakDetail: z.string().max(400).optional(),
  resetAck: z.string().max(80).optional(),
  resetFailures: z.array(z.string().max(300)).max(20).optional(),
  diskFreeBytes: z.number().int().min(0).max(1e15).optional(),
  diskTotalBytes: z.number().int().min(0).max(1e15).optional(),
  revision: z.string().regex(/^[0-9a-f]{7,40}$/i).optional(),
});

export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  }
  const body = await request.json().catch(() => null);
  const parsed = bodySchema.safeParse(body);
  if (!parsed.success) return deskJson({ ok: false, message: "Heartbeat needs a label and tool flags." }, 400);
  const store = getStore();
  const backup = parseOauthBackup(body && typeof body === "object" ? (body as { oauthBackup?: unknown }).oauthBackup : undefined);
  for (const item of backup) {
    const routed = routeMirror(store, item);
    if (routed) store.restoreTokenMirror(routed);
  }
  restoreFacebookMirror(store, body && typeof body === "object" ? (body as { facebookBackup?: unknown }).facebookBackup : undefined);
  restoreArm(store, body && typeof body === "object" ? (body as { armBackup?: unknown }).armBackup : undefined);
  const now = new Date().toISOString();
  store.setSetting("worker_last_seen", now);
  store.setSetting("worker_label", parsed.data.label.slice(0, 80));
  store.setSetting("worker_ffmpeg", parsed.data.ffmpeg ? "true" : "false");
  if (parsed.data.ffprobe != null) store.setSetting("worker_ffprobe", parsed.data.ffprobe ? "true" : "false");
  if (parsed.data.piper != null) {
    const lessac = parsed.data.piper && parsed.data.piperVoice === "en_US-lessac-medium";
    store.setSetting("worker_piper", lessac ? "true" : "false");
    if (parsed.data.piperVoice) store.setSetting("worker_piper_voice", parsed.data.piperVoice.slice(0, 80));
    if (parsed.data.piperDetail) store.setSetting("worker_piper_detail", parsed.data.piperDetail.slice(0, 400));
  }
  if (parsed.data.blender != null) {
    store.setSetting("worker_blender", parsed.data.blender && parsed.data.blenderPath?.includes("Blender 5.3") ? "true" : "false");
    if (parsed.data.blenderPath) store.setSetting("worker_blender_path", parsed.data.blenderPath.slice(0, 300));
  }
  const reportedFemale = parsed.data.espeak && parsed.data.espeakGender === "F" && Boolean(parsed.data.espeakVoice);
  const legacyReport = parsed.data.espeak && !parsed.data.espeakGender;
  store.setSetting("worker_espeak", reportedFemale || legacyReport ? "true" : "false");
  if (parsed.data.espeakPath) store.setSetting("worker_espeak_path", parsed.data.espeakPath.slice(0, 300));
  if (parsed.data.espeakVoice) store.setSetting("worker_espeak_voice", parsed.data.espeakVoice.slice(0, 80));
  if (parsed.data.espeakGender) store.setSetting("worker_espeak_gender", parsed.data.espeakGender.slice(0, 8));
  if (parsed.data.espeakDetail) store.setSetting("worker_espeak_detail", parsed.data.espeakDetail.slice(0, 400));
  if (parsed.data.diskFreeBytes != null) store.setSetting("worker_disk_free", String(parsed.data.diskFreeBytes));
  if (parsed.data.diskTotalBytes != null) store.setSetting("worker_disk_total", String(parsed.data.diskTotalBytes));
  if (parsed.data.revision) store.setSetting("worker_revision", parsed.data.revision.toLowerCase());
  const resetId = store.setting("generation_reset_id") || "";
  if (parsed.data.resetAck && parsed.data.resetAck === resetId) {
    store.setSetting("generation_reset_acked", parsed.data.resetAck);
    store.setSetting("generation_reset_failures", JSON.stringify(parsed.data.resetFailures || []));
  }
  const pilot = store.listChannels().find((channel) => channel.activation === "pilot");
  const acked = store.setting("generation_reset_acked") || "";
  return deskJson({
    ok: true,
    message: "Heartbeat stored.",
    seenAt: now,
    dailyTarget: pilot?.dailyTarget ?? 3,
    oauthMirror: store.listTokenMirrors(),
    facebookMirror: store.setting(FACEBOOK_SETTING) || null,
    armMirror: deskArm(store),
    resetGeneration: resetId && resetId !== acked ? resetId : null,
  });
}
