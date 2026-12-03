import { DailyRun } from "@/components/daily-run";
import { DeskLocked } from "@/components/desk-locked";
import { GenerateForm } from "@/components/generate-form";
import { pageDesk } from "@/lib/shorts/access";
import { describeDailyRun } from "@/lib/shorts/daily";

export default async function OverviewPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const run = describeDailyRun(desk.store);

  return (
    <div className="mx-auto max-w-2xl space-y-8">
      <div className="space-y-3 text-center">
        <h1 className="text-4xl font-semibold tracking-tight text-balance sm:text-5xl">Everyday Why</h1>
        <p className="text-base leading-7 text-muted">
          Enter one topic and click Create Video. There is no daily limit, so you can queue as many as you want. The laptop builds the 3D scene, narration, captions, and music after you close this page. Nothing is uploaded while auto-publishing is off.
        </p>
      </div>
      <GenerateForm />
      <DailyRun initial={run} />
    </div>
  );
}
