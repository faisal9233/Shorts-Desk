import { DailyRun } from "@/components/daily-run";
import { DeskLocked } from "@/components/desk-locked";
import { KidsEpisode } from "@/components/kids-episode";
import { pageDesk } from "@/lib/shorts/access";
import { describeDailyRun } from "@/lib/shorts/daily";
import { ensureTodayEpisode, episodeView, listHistory, readHostCheck } from "@/lib/shorts/kids/service";

export default async function OverviewPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const run = describeDailyRun(desk.store);

  return (
    <div className="mx-auto max-w-2xl space-y-8">
      <div className="space-y-3 text-center">
        <h1 className="text-4xl font-semibold tracking-tight text-balance sm:text-5xl">Kids episodes</h1>
        <p className="text-base leading-7 text-muted">
          One button starts the daily AI run: an original 5 to 10 minute Hindi story with Bunny, Pip, Momo, and Lulu, narrated, animated in 3D, subtitled, and checked on the Windows laptop. YouTube stays off.
        </p>
      </div>
      <KidsEpisode initial={episodeView(ensureTodayEpisode(), new Date(), readHostCheck(), listHistory())} />
      <details className="rounded-2xl border border-line bg-white px-4 py-3">
        <summary className="cursor-pointer text-sm text-muted">Earlier Shorts tools</summary>
        <div className="mt-4">
          <DailyRun initial={run} />
        </div>
      </details>
    </div>
  );
}
