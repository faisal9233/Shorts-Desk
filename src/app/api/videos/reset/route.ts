import { randomUUID } from "crypto";
import { deskJson, guardAction, guardRead } from "@/lib/shorts/access";
import { previewGeneratedWork, RESET_CONFIRMATION, resetGeneratedWork } from "@/lib/shorts/reset-videos";
import { dashboardMode } from "@/lib/shorts/session";

export async function GET(request: Request) {
  const access = await guardRead(request);
  if (access instanceof Response) return access;
  const preview = previewGeneratedWork(access.store);
  const resetId = access.store.setting("generation_reset_id") || "";
  const acked = access.store.setting("generation_reset_acked") || "";
  const failures = readFailures(access.store.setting("generation_reset_failures"));
  return deskJson({
    ok: true,
    preview,
    laptopCleared: Boolean(resetId) && resetId === acked && failures.length === 0,
    laptopFailures: failures,
  });
}

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const body = (await request.json().catch(() => null)) as { confirmation?: unknown } | null;
  if (body?.confirmation !== RESET_CONFIRMATION) {
    return deskJson({ ok: false, message: `Type ${RESET_CONFIRMATION} to clear generated videos. Nothing was deleted.` }, 400);
  }
  const before = previewGeneratedWork(access.store);
  const channel = access.store.listChannels().find((item) => item.activation === "pilot");
  const youtubeId = channel?.youtubeChannelId || null;
  const target = channel?.dailyTarget ?? null;
  const hadToken = channel ? access.store.hasToken(channel.id) : false;
  const report = resetGeneratedWork(access.store, access.media);
  const resetId = randomUUID();
  access.store.setSetting("generation_reset_id", resetId);
  access.store.setSetting("generation_reset_failures", "[]");
  const hosted = dashboardMode() || process.env.RENDER === "true";
  if (hosted) access.store.setSetting("generation_reset_acked", "");
  else access.store.setSetting("generation_reset_acked", resetId);
  const after = access.store.listChannels().find((item) => item.activation === "pilot");
  const preserved =
    after?.youtubeChannelId === youtubeId && after?.dailyTarget === target && (channel ? access.store.hasToken(channel.id) === hadToken : true);
  const laptopWaiting = hosted;
  const complete = report.complete && preserved && !laptopWaiting && report.filesLeftOnAnotherComputer === 0;
  const parts = [
    `Cleared ${report.videos} video records and ${report.jobs} jobs on this desk.`,
    report.filesDeleted ? `Deleted ${report.filesDeleted} local files.` : "No generated file was stored on this computer.",
  ];
  if (report.youtubeRecordsCleared) {
    parts.push(`${report.youtubeRecordsCleared} Shorts Desk records referred to videos already on YouTube. Those YouTube videos were not deleted.`);
  }
  if (report.filesFailed.length) parts.push(`These files could not be deleted: ${report.filesFailed.join(" ")}`);
  if (report.filesLeftOnAnotherComputer) parts.push(`${report.filesLeftOnAnotherComputer} files are on another computer and were not deleted here.`);
  if (laptopWaiting) parts.push("The laptop worker deletes its copies on the next check-in. This report does not claim those copies are gone yet.");
  if (!preserved) parts.push("The channel check after reset did not match. Review Channels before starting another run.");
  parts.push("The YouTube connection, Dunya Ki Sair channel, Daily Video Target, and worker registration were left in place.");
  return deskJson({
    ok: preserved,
    complete,
    before,
    report,
    preserved,
    message: parts.join(" "),
  });
}

function readFailures(value: string | undefined) {
  if (!value) return [];
  try {
    const parsed = JSON.parse(value) as unknown;
    return Array.isArray(parsed) ? parsed.filter((item) => typeof item === "string") : [];
  } catch {
    return [];
  }
}
