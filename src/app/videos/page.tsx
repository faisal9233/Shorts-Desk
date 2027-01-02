import { DeskLocked } from "@/components/desk-locked";
import { PageHead, Stat } from "@/components/studio/bits";
import { Badge } from "@/components/ui/badge";
import { pageDesk } from "@/lib/shorts/access";
import { counts, dayKey, listRuns, runForDay } from "@/lib/studio/engine";
import { studioContext, withStudio } from "@/lib/studio/service";
import { topicByNo } from "@/lib/studio/topics";

export const dynamic = "force-dynamic";

const TONE = { published: "good", made: "warn", working: "neutral", failed: "bad" } as const;
const LABEL = { published: "Published", made: "Made, waiting to upload", working: "Being made", failed: "Failed" } as const;

export default async function VideosPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const data = withStudio((db) => {
    studioContext(db);
    const today = runForDay(db, dayKey(new Date()));
    return { counts: counts(db), runs: listRuns(db, 60), todayDone: today?.status === "published" };
  });
  const c = data.counts;

  return (
    <div className="space-y-8">
      <PageHead title="Videos" detail="One video a day. When today's video is made and uploaded, pending becomes 0." />
      <div className="grid grid-cols-3 gap-3">
        <Stat label="Made" value={c.made} />
        <Stat label="Pending" value={c.pending} tone={c.pending ? "warn" : "good"} note={c.pending ? "Not uploaded yet" : data.todayDone ? "Today's video is out" : "Nothing waiting"} />
        <Stat label="Published" value={c.published} tone="good" />
      </div>
      <section className="space-y-3">
        <h2 className="text-xl font-semibold">All videos</h2>
        {data.runs.length ? (
          <ul className="divide-y divide-line rounded-2xl border border-line bg-white">
            {data.runs.map((run) => {
              const topic = topicByNo(run.topicNo);
              return (
                <li key={run.id} className="flex flex-wrap items-center justify-between gap-3 px-4 py-3 text-sm">
                  <div className="min-w-0">
                    <p className="font-medium">{run.output.meta?.title || topic?.title || `Topic #${run.topicNo}`}</p>
                    <p className="text-xs text-muted">
                      {run.dayKey} · topic #{run.topicNo}
                      {run.output.youtubeUrl ? (
                        <> · <a className="underline" href={run.output.youtubeUrl} target="_blank" rel="noreferrer">YouTube</a></>
                      ) : null}
                      {run.output.facebookUrl ? (
                        <> · <a className="underline" href={run.output.facebookUrl} target="_blank" rel="noreferrer">Facebook</a></>
                      ) : null}
                    </p>
                  </div>
                  <Badge tone={TONE[run.status]}>{LABEL[run.status]}</Badge>
                </li>
              );
            })}
          </ul>
        ) : (
          <p className="rounded-2xl border border-line bg-white p-4 text-sm text-muted">No videos yet. Press 1. Start Kids Channel on Home.</p>
        )}
      </section>
    </div>
  );
}
