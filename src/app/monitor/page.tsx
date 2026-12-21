import { headers } from "next/headers";
import { SignOutButton } from "@/components/login-form";
import { ArmForm, SchedulerButton } from "@/components/video-actions";
import { Badge } from "@/components/ui/badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { oauthSetup } from "@/lib/shorts/oauth";
import { oauthCallbackUri, publicDeskOrigin } from "@/lib/shorts/public-origin";
import { dashboardMode } from "@/lib/shorts/session";
import { healthFromTools, hostedToolHealth, monitorSnapshot } from "@/lib/shorts/system";
import { formatSgt } from "@/lib/shorts/time";
import { workerPresence, youtubeConnectionLabel } from "@/lib/shorts/connection-status";
import { deploymentHealth } from "@/lib/shorts/worker-link";
import { googleClientId, googleClientSecret } from "@/lib/app-keys";

export default async function MonitorPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const store = desk.store;
  const tasks = store.listTasks();
  const videos = store.listVideos();
  const topics = store.listTopics();
  const renderWaiting = topics.filter((topic) => topic.status === "pending").length;
  const renderClaimed = topics.filter((topic) => topic.status === "claimed").length;
  const snapshot = monitorSnapshot({
    tasks,
    queueWaiting: store.listQueue().filter((item) => item.state === "waiting_publish" || item.state === "waiting_quality").length,
    rendering: videos.filter((video) => video.status === "rendering").length,
    uploadsArmed: store.uploadArmed(),
  });
  const diskGb = (bytes: number) => `${(bytes / 1024 ** 3).toFixed(1)} GB`;
  const presence = workerPresence(store.setting("worker_last_seen") || null);
  const pilot = store.listChannels().find((channel) => channel.activation === "pilot");
  const youtube = youtubeConnectionLabel({ hasToken: Boolean(pilot && store.hasToken(pilot.id)), connectionStatus: pilot?.connectionStatus || null });
  const headerList = await headers();
  const origin = publicDeskOrigin({
    forwardedHost: headerList.get("x-forwarded-host"),
    forwardedProto: headerList.get("x-forwarded-proto"),
    host: headerList.get("host"),
    renderExternalUrl: process.env.RENDER_EXTERNAL_URL,
  });
  const oauth = oauthSetup({
    clientId: googleClientId(),
    clientSecret: googleClientSecret(),
    redirectUri: origin ? oauthCallbackUri(origin, process.env.YOUTUBE_REDIRECT_URI) : undefined,
  });
  const deployment = deploymentHealth();
  const tools = deployment.host === "render"
    ? hostedToolHealth({
        ffmpeg: store.setting("worker_ffmpeg") ?? null,
        ffprobe: store.setting("worker_ffprobe") ?? null,
        piper: store.setting("worker_piper") ?? null,
        piperVoice: store.setting("worker_piper_voice") ?? null,
        piperDetail: store.setting("worker_piper_detail") ?? null,
        blender: store.setting("worker_blender") ?? null,
        blenderPath: store.setting("worker_blender_path") ?? null,
        espeak: store.setting("worker_espeak") ?? null,
        espeakDetail: store.setting("worker_espeak_detail") ?? null,
      })
    : snapshot.tools;
  const health = healthFromTools(tools);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">System</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-muted">
          Agent health is {health.agentHealth}. Laptop worker: {presence.label}. YouTube connection: {youtube.label}. Rendering does not run on the hosted service.
        </p>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardTitle>Worker</CardTitle>
          <CardDescription>{health.workerStatus}</CardDescription>
          <dl className="mt-4 space-y-2 text-sm">
            <div>Worker: {presence.label}. {presence.detail}</div>
            <div>YouTube: {youtube.label}. {youtube.detail}</div>
            <div>Render jobs waiting: {renderWaiting}</div>
            <div>Render jobs claimed: {renderClaimed}</div>
            <div>Queue waiting: {snapshot.queueWaiting}</div>
            <div>Rendering now: {snapshot.rendering}</div>
            <div>YouTube API: {oauth.ready ? "OAuth client configured" : `Missing ${oauth.missing.join(", ") || "setup"}`}</div>
            <div>Password stored: {oauth.passwordRequested ? "yes" : "no"}</div>
            <div>Persistence: {deployment.persistence === "ephemeral" ? "ephemeral hosted copy" : "local SQLite"}</div>
            <div>Deploy: {deployment.host}{deployment.commit ? ` · ${deployment.commit.slice(0, 7)}` : ""} · auto-deploy on push to main</div>
            <div>Last error: {snapshot.lastFailure?.error || "None yet"}</div>
            <div>Local model: {snapshot.ollama}</div>
            <div>Uploads: {snapshot.uploadsArmed ? "armed" : "locked"}</div>
            <div>
              Disk: {diskGb(snapshot.disk.usedBytes)} used of {diskGb(snapshot.disk.totalBytes)}
            </div>
            <div>Last success: {snapshot.lastSuccess ? `${snapshot.lastSuccess.task} · ${formatSgt(snapshot.lastSuccess.completedAt || snapshot.lastSuccess.startedAt)}` : "None yet"}</div>
            <div>Last failure: {snapshot.lastFailure ? `${snapshot.lastFailure.task} · ${snapshot.lastFailure.error}` : "None yet"}</div>
          </dl>
          <div className="mt-4 flex flex-wrap gap-2">
            <SchedulerButton />
            {dashboardMode() ? <SignOutButton /> : null}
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
          {tools.map((tool) => (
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
