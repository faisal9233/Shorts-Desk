import Link from "next/link";
import { DeskLocked } from "@/components/desk-locked";
import { PageHead, Stat } from "@/components/studio/bits";
import { TodayWork } from "@/components/studio/today-work";
import { pageDesk } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { openStudioDb } from "@/lib/studio/db";
import { listIssues, listRuns } from "@/lib/studio/engine";
import { marketingReport, type MarketingReport } from "@/lib/studio/marketing-report";
import { studioContext, withStudio } from "@/lib/studio/service";
import { studioOverview } from "@/lib/studio/view";
import { googleClientId, googleClientSecret } from "@/lib/app-keys";
import { whyTodayView, withWhy } from "@/lib/why/engine";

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
  const why = withWhy((whyDb) => whyTodayView(whyDb));
  let report: MarketingReport;
  const db = openStudioDb();
  try {
    report = await marketingReport(db, getStore(), { clientId: googleClientId(), clientSecret: googleClientSecret() });
  } catch {
    report = { ok: false, message: "The report could not be read right now." };
  } finally {
    db.close();
  }

  return (
    <div className="space-y-8">
      <PageHead
        title="Home"
        detail="Two channels, two buttons. Each day press 1. Start Kids Channel for Faisal and Bunny (kids, 1000 topics), then, once that video is done, 2. Start City Series for Dunya Ki Sair (Urdu city tours). The agents make each video, title, tags, thumbnail and description, then upload it to that channel's YouTube and Facebook."
      />
      <TodayWork initial={today} why={why} />
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <Stat label="Videos made" value={counts.made} />
        <Stat label="Published" value={counts.published} tone="good" />
        <Stat label="Topics left" value={counts.topicsPending} note={`of ${counts.topicsTotal}`} />
        <Stat label="Open issues" value={data.openIssues} tone={data.openIssues ? "warn" : "good"} note={data.openIssues ? "See the Issues tab" : "All clear"} />
      </div>
      <section className="space-y-3 rounded-2xl border border-line bg-white p-4">
        <h2 className="text-lg font-semibold">Marketing report</h2>
        {report.ok ? (
          <>
            <p className="text-sm leading-6">
              Last 7 days: <strong>{report.weekViews.toLocaleString("en-US")}</strong> views on {report.weekVideos} video{report.weekVideos === 1 ? "" : "s"} and their Shorts.
              {report.bestCategory ? (
                <>
                  {" "}Best category so far: <strong>{report.bestCategory.name}</strong> ({report.bestCategory.average.toLocaleString("en-US")} views a video).
                </>
              ) : null}
            </p>
            <ol className="space-y-1 text-sm">
              {report.top.map((row) => (
                <li key={row.url} className="flex flex-wrap justify-between gap-2 border-t border-line pt-1">
                  <a href={row.url} className="underline" target="_blank" rel="noreferrer">
                    #{row.topicNo} {row.title}
                  </a>
                  <span className="text-muted">
                    {row.views.toLocaleString("en-US")} views{row.shortViews ? ` + ${row.shortViews.toLocaleString("en-US")} on the Short` : ""} · {row.likes.toLocaleString("en-US")} likes
                  </span>
                </li>
              ))}
            </ol>
            <p className="text-xs text-muted">Read from YouTube; updated every 30 minutes.</p>
          </>
        ) : (
          <p className="text-sm text-muted">{report.message}</p>
        )}
      </section>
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
