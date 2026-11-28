import { ArmForm, SchedulerButton } from "@/components/video-actions";
import { Badge } from "@/components/ui/badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { monitorSnapshot } from "@/lib/shorts/system";
import { formatSgt } from "@/lib/shorts/time";

export default async function MonitorPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const store = desk.store;
  const tasks = store.listTasks();
  const videos = store.listVideos();
  const snapshot = monitorSnapshot({
    tasks,
    queueWaiting: store.listQueue().filter((item) => item.state === "waiting_publish" || item.state === "waiting_quality").length,
    rendering: videos.filter((video) => video.status === "rendering").length,
    uploadsArmed: store.uploadArmed(),
  });
  const diskGb = (bytes: number) => `${(bytes / 1024 ** 3).toFixed(1)} GB`;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">System</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-muted">
          Agent health is {snapshot.agentHealth}. The worker is local. A sleeping free host is not part of the render path.
        </p>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardTitle>Worker</CardTitle>
          <CardDescription>{snapshot.workerStatus}</CardDescription>
          <dl className="mt-4 space-y-2 text-sm">
            <div>Queue waiting: {snapshot.queueWaiting}</div>
            <div>Rendering now: {snapshot.rendering}</div>
            <div>Local model: {snapshot.ollama}</div>
            <div>Uploads: {snapshot.uploadsArmed ? "armed" : "locked"}</div>
            <div>
              Disk: {diskGb(snapshot.disk.usedBytes)} used of {diskGb(snapshot.disk.totalBytes)}
            </div>
            <div>Last success: {snapshot.lastSuccess ? `${snapshot.lastSuccess.task} · ${formatSgt(snapshot.lastSuccess.completedAt || snapshot.lastSuccess.startedAt)}` : "None yet"}</div>
            <div>Last failure: {snapshot.lastFailure ? `${snapshot.lastFailure.task} · ${snapshot.lastFailure.error}` : "None yet"}</div>
          </dl>
          <div className="mt-4">
            <SchedulerButton />
          </div>
        </Card>
        <Card>
          <CardTitle>Upload lock</CardTitle>
          <ArmForm armed={store.uploadArmed()} />
        </Card>
      </div>
      <Card>
        <CardTitle>Local tools</CardTitle>
        <ul className="mt-4 space-y-3">
          {snapshot.tools.map((tool) => (
            <li key={tool.name} className="flex items-start justify-between gap-3 text-sm">
              <span>
                {tool.name}
                <span className="block text-xs text-muted">{tool.detail}</span>
              </span>
              <Badge tone={tool.installed ? "good" : tool.required ? "bad" : "neutral"}>{tool.installed ? "Installed" : "Not installed"}</Badge>
            </li>
          ))}
        </ul>
      </Card>
    </div>
  );
}
