import Link from "next/link";
import { DeskLocked } from "@/components/desk-locked";
import { PageHead, Stat } from "@/components/studio/bits";
import { TodayWork } from "@/components/studio/today-work";
import { pageDesk } from "@/lib/shorts/access";
import { listIssues, listRuns } from "@/lib/studio/engine";
import { studioContext, withStudio } from "@/lib/studio/service";
import { studioOverview } from "@/lib/studio/view";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const data = withStudio((db) => {
    studioContext(db);
    const overview = studioOverview(db);
    const earlier = listRuns(db, 8).filter((run) => run.id !== overview.today.run?.id);
    return { ...overview, earlier: earlier.map((run) => ({ id: run.id, dayKey: run.dayKey, report: run.report })), openIssues: listIssues(db, "open").length };
  });
  const { today, counts } = data;

  return (
    <div className="space-y-8">
      <PageHead title="Home" detail="One topic a day, one by one from the 1000-topic list. Press Start Today Work and the agents make the video, title, tags, thumbnail and description, then upload it." />
      <TodayWork initial={today} />
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <Stat label="Videos made" value={counts.made} />
        <Stat label="Published" value={counts.published} tone="good" />
        <Stat label="Topics left" value={counts.topicsPending} note={`of ${counts.topicsTotal}`} />
        <Stat label="Open issues" value={data.openIssues} tone={data.openIssues ? "warn" : "good"} note={data.openIssues ? "See the Issues tab" : "All clear"} />
      </div>
      <section className="space-y-3">
        {data.earlier.length ? (
          <details className="rounded-2xl border border-line bg-white px-4 py-3">
            <summary className="cursor-pointer text-sm text-muted">Earlier daily reports</summary>
            <div className="mt-3 space-y-3">
              {data.earlier.map((run) => (
                <pre key={run.id} className="whitespace-pre-wrap border-t border-line pt-3 font-sans text-sm leading-6">{run.report}</pre>
              ))}
            </div>
          </details>
        ) : null}
        {data.openIssues ? (
          <p className="text-sm">
            <Link href="/issues" className="underline">Open the Issues tab</Link> to see what is not working.
          </p>
        ) : null}
      </section>
    </div>
  );
}
