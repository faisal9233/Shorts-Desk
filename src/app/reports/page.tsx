import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { buildReport } from "@/lib/shorts/reports";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { formatSgt } from "@/lib/shorts/time";

export default async function ReportsPage({ searchParams }: { searchParams: Promise<{ range?: string }> }) {
  const query = await searchParams;
  const range = query.range === "week" || query.range === "month" ? query.range : "day";
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const store = desk.store;
  const report = buildReport({ tasks: store.listTasks(), videos: store.listVideos(), range, now: new Date() });
  const channels = new Map(store.listChannels().map((channel) => [channel.id, channel.name]));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">Agent reports</h1>
          <p className="mt-2 text-sm text-muted">Singapore {range} starting {formatSgt(report.start)}.</p>
        </div>
        <div className="flex gap-2 text-sm">
          {(["day", "week", "month"] as const).map((item) => (
            <Link key={item} href={`/reports?range=${item}`} className={item === range ? "text-accent" : "text-muted"}>
              {item}
            </Link>
          ))}
        </div>
      </div>
      <div className="grid gap-3 sm:grid-cols-4">
        <Card>
          <p className="text-xs uppercase tracking-[0.14em] text-muted">Generated</p>
          <p className="mt-2 text-2xl">{report.generated}</p>
        </Card>
        <Card>
          <p className="text-xs uppercase tracking-[0.14em] text-muted">Checked</p>
          <p className="mt-2 text-2xl">{report.checked}</p>
        </Card>
        <Card>
          <p className="text-xs uppercase tracking-[0.14em] text-muted">Failed videos</p>
          <p className="mt-2 text-2xl">{report.failedVideos}</p>
        </Card>
        <Card>
          <p className="text-xs uppercase tracking-[0.14em] text-muted">Uploaded</p>
          <p className="mt-2 text-2xl">{report.uploaded}</p>
        </Card>
      </div>
      <Card>
        <CardTitle>By agent</CardTitle>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="text-xs uppercase tracking-[0.14em] text-muted">
              <tr>
                <th className="py-2">Agent</th>
                <th>Tasks</th>
                <th>Succeeded</th>
                <th>Failed</th>
                <th>Generated</th>
                <th>Checked</th>
                <th>Uploaded</th>
              </tr>
            </thead>
            <tbody>
              {report.rollups.map((row) => (
                <tr key={row.agent} className="border-t border-line">
                  <td className="py-2 capitalize">{row.agent}</td>
                  <td>{row.tasks}</td>
                  <td>{row.succeeded}</td>
                  <td>{row.failed}</td>
                  <td>{row.generated}</td>
                  <td>{row.checked}</td>
                  <td>{row.uploaded}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
      <Card>
        <CardTitle>Task log</CardTitle>
        {report.tasks.length === 0 ? <CardDescription>No agent tasks in this period.</CardDescription> : null}
        <ul className="mt-3 divide-y divide-line">
          {report.tasks.slice(0, 40).map((task) => (
            <li key={task.id} className="grid gap-1 py-3 text-sm md:grid-cols-[140px_1fr]">
              <div>
                <Badge tone={task.success ? "good" : "bad"}>{task.success ? "Success" : "Failure"}</Badge>
                <p className="mt-2 text-xs text-muted">{task.agent}</p>
              </div>
              <div>
                <p className="font-medium">{task.task}</p>
                <p className="text-muted">
                  {channels.get(task.channelId || "") || "No channel"}
                  {task.videoId ? ` · ${task.videoId.slice(0, 8)}` : ""}
                  {" · "}
                  {formatSgt(task.startedAt)}
                  {task.completedAt ? ` to ${formatSgt(task.completedAt)}` : ""}
                </p>
                <p className="text-muted">Tools: {task.tools.join(", ") || "none"}</p>
                {task.error ? <p className="text-bad">{task.error}</p> : null}
                <p>Next: {task.nextAction}</p>
              </div>
            </li>
          ))}
        </ul>
      </Card>
    </div>
  );
}
