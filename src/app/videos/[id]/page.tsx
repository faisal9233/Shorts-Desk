import Link from "next/link";
import { notFound } from "next/navigation";
import { VideoActions } from "@/components/video-actions";
import { Badge } from "@/components/ui/badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { STATUS_LABEL, statusTone } from "@/lib/shorts/labels";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { formatSgt } from "@/lib/shorts/time";

export default async function VideoPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const store = desk.store;
  const video = store.getVideo(id);
  if (!video) notFound();
  const channel = store.getChannel(video.channelId);
  const queue = store.queueFor(video.id);

  return (
    <div className="space-y-6">
      <Link href="/videos" className="text-sm text-muted hover:text-foreground">
        Back to the library
      </Link>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-3xl font-semibold tracking-tight">{video.title}</h1>
        <Badge tone={statusTone(video.status)}>{STATUS_LABEL[video.status]}</Badge>
      </div>
      <p className="text-sm text-muted">
        {channel?.name || "Unknown channel"} · created {formatSgt(video.createdAt)}
      </p>
      {video.filePath ? (
        <video className="mx-auto max-h-[70vh] rounded-2xl border border-line" controls src={`/api/media/${video.id}?kind=video`} poster={`/api/media/${video.id}?kind=thumb`} />
      ) : (
        <Card>
          <CardTitle>No file</CardTitle>
          <CardDescription>
            {video.error || "The file is not on this host. The laptop worker keeps the durable copy and can send a preview on its next check-in."}
          </CardDescription>
        </Card>
      )}
      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardTitle>Quality</CardTitle>
          <CardDescription>{video.quality?.summary || video.error || "Not checked."}</CardDescription>
          <ul className="mt-4 space-y-2 text-sm">
            {(video.quality?.checks || []).map((check) => (
              <li key={check.id} className="flex items-start justify-between gap-3">
                <span>
                  {check.label}
                  <span className="block text-xs text-muted">{check.detail}</span>
                </span>
                <Badge tone={check.passed ? "good" : "bad"}>{check.passed ? "Pass" : "Fail"}</Badge>
              </li>
            ))}
          </ul>
        </Card>
        <Card>
          <CardTitle>Publishing</CardTitle>
          <CardDescription>{queue ? `${queue.state.replaceAll("_", " ")} — ${queue.reason}` : "Not queued."}</CardDescription>
          <div className="mt-4">
            <VideoActions videoId={video.id} />
          </div>
          {video.youtubeUrl ? (
            <a className="mt-3 block text-sm text-accent" href={video.youtubeUrl}>
              {video.youtubeUrl}
            </a>
          ) : null}
        </Card>
      </div>
      <Card>
        <CardTitle>Script and storyboard</CardTitle>
        <p className="mt-3 whitespace-pre-wrap text-sm leading-6">{video.script || "No script was stored."}</p>
        <ol className="mt-4 space-y-3 text-sm">
          {video.scenes.map((scene, index) => (
            <li key={`${scene.heading}-${index}`}>
              <p className="text-xs uppercase tracking-[0.14em] text-accent">{scene.kicker}</p>
              <p className="font-medium">{scene.heading}</p>
              <p className="text-muted">{scene.body}</p>
            </li>
          ))}
        </ol>
      </Card>
    </div>
  );
}
