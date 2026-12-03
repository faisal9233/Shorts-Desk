import { ActivateButton, ChannelForm, DailyTargetForm } from "@/components/channel-form";
import { Badge } from "@/components/ui/badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { workerPresence, youtubeConnectionLabel } from "@/lib/shorts/connection-status";
import { formatSgt } from "@/lib/shorts/time";

export default async function ChannelsPage({ searchParams }: { searchParams: Promise<{ oauth?: string }> }) {
  const query = await searchParams;
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const store = desk.store;
  const channels = store.listChannels();
  const videos = store.listVideos();
  const worker = workerPresence(store.setting("worker_last_seen") || null);
  const oauthNote =
    query.oauth === "missing"
      ? "YouTube OAuth needs GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET on the host. No password was requested."
      : query.oauth === "connected"
        ? "YouTube authorized this channel. Uploads stay locked until you arm them."
        : query.oauth === "error"
          ? "YouTube did not return a token. Nothing was stored."
          : "";

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Channels</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-muted">
          Ten is the maximum. Only one channel is the pilot. Connecting YouTube uses Google&apos;s OAuth screen. This desk never asks for your Google password.
        </p>
        {oauthNote ? <p className="mt-3 text-sm text-accent">{oauthNote}</p> : null}
        <p className="mt-3 text-sm text-muted">Laptop worker: {worker.label}. {worker.detail}</p>
      </div>
      <div className="grid gap-4">
        {channels.map((channel) => {
          const mine = videos.filter((video) => video.channelId === channel.id);
          const uploaded = mine.filter((video) => video.status === "published");
          const latest = uploaded[0];
          const publishedToday = store.publishedToday(channel.id);
          const keptToday = store.slotsUsed(channel.id);
          const waiting = Math.max(0, keptToday - publishedToday);
          const youtube = youtubeConnectionLabel({ hasToken: store.hasToken(channel.id), connectionStatus: channel.connectionStatus });
          const reached = keptToday >= channel.dailyTarget;
          return (
            <Card key={channel.id}>
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <CardTitle>{channel.name}</CardTitle>
                  <CardDescription>{channel.niche}</CardDescription>
                </div>
                <Badge tone={channel.activation === "pilot" ? "warn" : "neutral"}>{channel.activation}</Badge>
              </div>
              <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2 lg:grid-cols-3">
                <Item label="Channel ID" value={channel.youtubeChannelId || "Not connected"} />
                <Item label="YouTube connection" value={youtube.label} />
                <Item label="Daily Video Target" value={`${channel.dailyTarget} generated per Singapore day`} />
                <Item label="Generated" value={String(mine.length)} />
                <Item label="Uploaded" value={String(uploaded.length)} />
                <Item label="Views" value={channel.viewsSource === "youtube_api" && channel.totalViews != null ? String(channel.totalViews) : "Unavailable"} />
                <Item label="Subscribers" value={channel.subscriberCount == null ? "Unavailable" : String(channel.subscriberCount)} />
                <Item label="Latest upload" value={latest?.uploadedAt ? formatSgt(latest.uploadedAt) : "None"} />
                <Item label="Agent" value={channel.agentStatus} />
                <Item
                  label="Today"
                  value={
                    reached
                      ? `Daily Video Target reached. ${keptToday} generated, ${publishedToday} uploaded. Resets at midnight Singapore time.`
                      : `${keptToday} of ${channel.dailyTarget} generated today. ${publishedToday} uploaded. ${waiting} waiting for review.`
                  }
                />
              </dl>
              <div className="mt-4">
                <DailyTargetForm channelId={channel.id} target={channel.dailyTarget} />
                <p className="mt-2 max-w-xl text-xs leading-5 text-muted">
                  Daily Video Target counts videos generated today. Failed and cancelled videos are not included. Uploaded videos are counted separately, and YouTube&apos;s own quota still limits publishing.
                </p>
              </div>
              <div className="mt-4 flex flex-wrap items-end justify-between gap-3">
                <a className="text-sm text-accent underline-offset-4 hover:underline" href={`/api/youtube/oauth/start?channelId=${channel.id}`}>
                  Connect with YouTube OAuth
                </a>
                {channel.activation === "pilot" ? <p className="text-xs text-muted">This is the active pilot.</p> : <ActivateButton channelId={channel.id} disabled={channel.activation === "disabled"} />}
              </div>
            </Card>
          );
        })}
      </div>
      <Card>
        <CardTitle>Add a channel</CardTitle>
        <CardDescription>New channels are standby. They do not publish and they do not render until you replace the pilot.</CardDescription>
        <div className="mt-4 max-w-md">
          <ChannelForm />
        </div>
      </Card>
    </div>
  );
}

function Item({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-xs uppercase tracking-[0.14em] text-muted">{label}</dt>
      <dd className="mt-1">{value}</dd>
    </div>
  );
}
