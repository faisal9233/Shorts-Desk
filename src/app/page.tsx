import { DailyRun } from "@/components/daily-run";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { describeDailyRun } from "@/lib/shorts/daily";

export default async function OverviewPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const run = describeDailyRun(desk.store);

  return (
    <div className="mx-auto max-w-2xl space-y-8">
      <div className="space-y-3 text-center">
        <h1 className="text-4xl font-semibold tracking-tight text-balance sm:text-5xl">Today’s {run.dailyTarget} Shorts</h1>
        <p className="text-base leading-7 text-muted">
          Turn on the laptop, then start the run once. The worker writes, renders, and, when you have allowed it, uploads. This page does not need to stay open.
        </p>
      </div>
      <DailyRun initial={run} />
    </div>
  );
}
