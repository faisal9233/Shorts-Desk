import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { STATUS_LABEL, statusTone } from "@/lib/shorts/labels";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { summarize } from "@/lib/shorts/stats";
import { monitorSnapshot } from "@/lib/shorts/system";
import { workerLink } from "@/lib/shorts/worker-link";
import { formatSgt } from "@/lib/shorts/time";

export default async function OverviewPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const store = desk.store;
  const channels = store.listChannels();
  const videos = store.listVideos();
  const queue = store.listQueue();
  const stats = summarize({ channels, videos, queue, now: new Date() });
  const health = monitorSnapshot({
    tasks: store.listTasks(),
    queueWaiting: queue.filter((item) => item.state === "waiting_publish" || item.state === "waiting_quality").length,
    rendering: videos.filter((video) => video.status === "rendering").length,
    uploadsArmed: store.uploadArmed(),
  });
  const worker = workerLink(store.setting("worker_last_seen") || null);
  const recent = videos.slice(0, 5);
  const cards = [
    ["Total channels", String(stats.totalChannels), "10 is the ceiling"],
    ["Active channels", String(stats.activeChannels), "Only the pilot produces Shorts"],
    ["Connected channels", String(stats.connectedChannels), "YouTube OAuth completed"],
    ["Videos generated", String(stats.videosGenerated), "Includes blocked attempts"],
    ["Videos uploaded", String(stats.videosUploaded), "Only after YouTube returns a video id"],
    ["Uploaded today", String(stats.uploadedToday), "Singapore calendar day"],
    ["Daily upload progress", `${stats.uploadedToday} / ${stats.dailyUploadTarget}`, "Published today against the pilot target"],
    ["Uploaded this week", String(stats.uploadedThisWeek), "Week starts Monday, Singapore time"],
    ["Uploaded this month", String(stats.uploadedThisMonth), "Singapore calendar month"],
    ["Waiting for quality", String(stats.waitingQuality), "Still inside the check"],
    ["Publishing queue", String(stats.waitingPublishing), "Held. Not sent."],
    ["Failed videos", String(stats.failed), "Publishing is blocked"],
    ["Agent health", health.agentHealth, worker.detail],
    ["Total views", stats.totalViews == null ? "Unavailable" : String(stats.totalViews), stats.viewsLabel],
    ["Subscribers", stats.totalSubscribers == null ? "Unavailable" : String(stats.totalSubscribers), stats.subscribersLabel],
    ["Estimated revenue", stats.estimatedRevenue == null ? "Not provided" : stats.estimatedRevenue.toFixed(2), stats.revenueLabel],
  ];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Overview</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-muted">
          The pilot channel can make up to three Shorts today. The other nine channel slots stay on standby. Nothing here is a view count, a subscriber count, or revenue unless YouTube Analytics has supplied it.
        </p>
      </div>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {cards.map(([label, value, detail]) => (
          <Card key={label}>
            <p className="text-xs uppercase tracking-[0.16em] text-muted">{label}</p>
            <p className="mt-2 text-2xl font-semibold">{value}</p>
            <CardDescription>{detail}</CardDescription>
          </Card>
        ))}
      </div>
      <Card>
        <CardTitle>Latest videos</CardTitle>
        {recent.length === 0 ? (
          <CardDescription>No Shorts yet. Open Produce and give the pilot one specific topic plus your own note.</CardDescription>
        ) : (
          <ul className="mt-4 divide-y divide-line">
            {recent.map((video) => (
              <li key={video.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
                <div>
                  <Link href={`/videos/${video.id}`} className="font-medium hover:text-accent">
                    {video.title}
                  </Link>
                  <p className="text-xs text-muted">{formatSgt(video.createdAt)}</p>
                </div>
                <Badge tone={statusTone(video.status)}>{STATUS_LABEL[video.status]}</Badge>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
