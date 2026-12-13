import { DeskLocked } from "@/components/desk-locked";
import { PageHead, ProgressBar, Stat } from "@/components/studio/bits";
import { TopicList, type TopicRow } from "@/components/studio/topic-list";
import { pageDesk } from "@/lib/shorts/access";
import { counts, topicStatus } from "@/lib/studio/engine";
import { withStudio } from "@/lib/studio/service";
import { TOPICS } from "@/lib/studio/topics";

export const dynamic = "force-dynamic";

export default async function TopicsPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const data = withStudio((db) => {
    const state = topicStatus(db);
    const rows: TopicRow[] = TOPICS.map((topic) => {
      const row = state.get(topic.no);
      const status = row?.status === "done" ? "done" : row?.status === "in_progress" ? "in_progress" : "pending";
      return { no: topic.no, title: topic.title, category: topic.category, status, completedAt: row?.completed_at || null };
    });
    return { rows, counts: counts(db) };
  });
  const c = data.counts;
  const done = data.rows.filter((row) => row.status === "done").sort((a, b) => (b.completedAt || "").localeCompare(a.completedAt || ""));

  return (
    <div className="space-y-8">
      <PageHead title="Topics" detail="The 1000-topic list, used one by one in order. A topic is complete when its video is published." />
      <div className="grid grid-cols-3 gap-3">
        <Stat label="Complete" value={c.topicsDone} tone="good" />
        <Stat label="Pending" value={c.topicsPending} />
        <Stat label="Total" value={c.topicsTotal} />
      </div>
      <ProgressBar percent={Math.round((c.topicsDone / c.topicsTotal) * 100)} />
      <section className="space-y-3">
        <h2 className="text-xl font-semibold">Completed topics</h2>
        {done.length ? (
          <ul className="space-y-1 text-sm">
            {done.slice(0, 30).map((row) => (
              <li key={row.no}>
                ✔ #{row.no} {row.title} <span className="text-muted">· {row.completedAt?.slice(0, 10)}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-sm text-muted">No topic is complete yet.</p>
        )}
      </section>
      <section className="space-y-3">
        <h2 className="text-xl font-semibold">All topics</h2>
        <TopicList rows={data.rows} />
      </section>
    </div>
  );
}
