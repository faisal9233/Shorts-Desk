import Link from "next/link";
import { DeskLocked } from "@/components/desk-locked";
import { PageHead } from "@/components/studio/bits";
import { Badge } from "@/components/ui/badge";
import { pageDesk } from "@/lib/shorts/access";
import { studioContext, withStudio } from "@/lib/studio/service";

export const dynamic = "force-dynamic";

export default async function SocialPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;
  const { social, worker } = withStudio((db) => studioContext(db));

  return (
    <div className="space-y-8">
      <PageHead title="Social" detail="Connect YouTube and Facebook once. After that, every finished video is published by itself." />
      <div className="grid gap-4 sm:grid-cols-2">
        {social.map((item) => (
          <section key={item.platform} className="space-y-3 rounded-3xl border border-line bg-white p-6">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold">{item.platform === "youtube" ? "YouTube" : "Facebook"}</h2>
              <Badge tone={item.connected ? "good" : "bad"}>{item.label}</Badge>
            </div>
            <p className="text-sm leading-6 text-muted">{item.detail}</p>
            {item.platform === "youtube" ? (
              <Link href="/channels" className="inline-flex rounded-full border border-line px-4 py-2 text-sm hover:bg-[#f6f4ef]">
                {item.connected ? "Manage YouTube" : "Connect YouTube"}
              </Link>
            ) : (
              <span className="inline-flex rounded-full border border-dashed border-line px-4 py-2 text-sm text-muted">Facebook connect: coming next</span>
            )}
          </section>
        ))}
      </div>
      <section className="flex items-center justify-between rounded-2xl border border-line bg-white p-4 text-sm">
        <div>
          <p className="font-medium">Laptop worker</p>
          <p className="text-muted">The laptop makes the voice and animation, then hands the video to the uploads.</p>
        </div>
        <Badge tone={worker.label === "Running" ? "good" : worker.label === "Offline" ? "bad" : "warn"}>{worker.label}</Badge>
      </section>
      <p className="text-xs leading-5 text-muted">
        Every upload is marked &quot;Made for kids&quot; and &quot;Altered or synthetic content: Yes&quot;.
      </p>
    </div>
  );
}
