import Link from "next/link";
import { GenerateForm } from "@/components/generate-form";
import { Badge } from "@/components/ui/badge";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";
import { STATUS_LABEL, statusTone } from "@/lib/shorts/labels";

export default async function OverviewPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const recent = desk.store.listVideos().slice(0, 4);

  return (
    <div className="mx-auto max-w-2xl space-y-12">
      <div className="space-y-3 text-center">
        <h1 className="text-4xl font-semibold tracking-tight text-balance sm:text-5xl">What should your Short be about?</h1>
        <p className="text-base leading-7 text-muted">Enter a topic. Shorts Desk writes the script, narrates it, adds captions, and renders a vertical video.</p>
      </div>
      <GenerateForm />
      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-medium text-muted">Recent</h2>
          <Link href="/videos" className="text-sm text-muted hover:text-foreground">
            All videos
          </Link>
        </div>
        {recent.length === 0 ? (
          <p className="rounded-2xl border border-dashed border-line px-4 py-6 text-center text-sm text-muted">Your finished Shorts will appear here.</p>
        ) : (
          <ul className="divide-y divide-line rounded-2xl border border-line bg-white">
            {recent.map((video) => (
              <li key={video.id} className="flex items-center justify-between gap-3 px-4 py-3">
                <Link href={`/videos/${video.id}`} className="truncate font-medium hover:underline">
                  {video.title}
                </Link>
                <Badge tone={statusTone(video.status)}>{video.status === "approved" ? "Video ready" : STATUS_LABEL[video.status]}</Badge>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
