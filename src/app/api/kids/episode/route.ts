import { deskJson, guardAction, guardRead } from "@/lib/shorts/access";
import { episodeView, queueDailyEpisode, readToday } from "@/lib/shorts/kids/service";

export async function GET(request: Request) {
  const access = await guardRead(request);
  if (access instanceof Response) return access;
  return deskJson({ ok: true, episode: episodeView(readToday()) });
}

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const stored = queueDailyEpisode();
  return deskJson({
    ok: true,
    duplicate: stored.duplicate,
    message: stored.duplicate
      ? "Today's episode is already on the desk. Nothing was uploaded."
      : "Today's five-minute episode is queued for the Windows laptop. Nothing was uploaded.",
    episode: episodeView(stored),
  });
}
