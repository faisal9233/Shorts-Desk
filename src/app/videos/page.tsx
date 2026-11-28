import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { STATUS_LABEL, statusTone } from "@/lib/shorts/labels";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { formatSgt } from "@/lib/shorts/time";

export default async function VideosPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const store = desk.store;
  const videos = store.listVideos();
  const channels = new Map(store.listChannels().map((channel) => [channel.id, channel.name]));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Video library</h1>
        <p className="mt-2 text-sm text-muted">Draft through Published, including Failed and Paused. A missing file is never treated as ready.</p>
      </div>
      {videos.length === 0 ? (
        <Card>
          <CardTitle>No Shorts yet</CardTitle>
          <CardDescription>Render the first one from Produce. The library stays empty until a real attempt is saved.</CardDescription>
        </Card>
      ) : (
        <div className="grid gap-4">
          {videos.map((video) => (
            <Card key={video.id} className="grid gap-4 md:grid-cols-[140px_1fr]">
              {video.thumbnailPath ? (
                // Local generated frame, not a remote optimizer image.
                // eslint-disable-next-line @next/next/no-img-element
                <img src={`/api/media/${video.id}?kind=thumb`} alt="" className="h-40 w-full rounded-xl object-cover md:h-full" />
              ) : (
                <div className="flex h-32 items-center justify-center rounded-xl border border-dashed border-line text-xs text-muted">No thumbnail</div>
              )}
              <div>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <Link href={`/videos/${video.id}`} className="text-lg font-semibold hover:text-accent">
                    {video.title}
                  </Link>
                  <Badge tone={statusTone(video.status)}>{STATUS_LABEL[video.status]}</Badge>
                </div>
                <p className="mt-1 text-sm text-muted">{channels.get(video.channelId) || "Unknown channel"}</p>
                <dl className="mt-3 grid gap-2 text-sm sm:grid-cols-2">
                  <div>Created {formatSgt(video.createdAt)}</div>
                  <div>Uploaded {video.uploadedAt ? formatSgt(video.uploadedAt) : "Not uploaded"}</div>
                  <div className="sm:col-span-2">
                    {video.youtubeUrl ? (
                      <a className="text-accent" href={video.youtubeUrl}>
                        {video.youtubeUrl}
                      </a>
                    ) : (
                      "No YouTube URL"
                    )}
                  </div>
                  <div className="sm:col-span-2 text-muted">{video.quality?.summary || video.error || "No quality report yet."}</div>
                </dl>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
