import Link from "next/link";
import { GenerateForm } from "@/components/generate-form";
import { DeskLocked } from "@/components/desk-locked";
import { pageDesk } from "@/lib/shorts/access";

const LINKS = [
  ["/channels", "Channels", "Pilot channel and YouTube connection."],
  ["/kids-episodes", "Kids episodes (old)", "The earlier five-minute garden episode button."],
  ["/shorts", "Shorts", "Rendered Shorts and their review status."],
  ["/reports", "Reports", "A plain record of what was made."],
  ["/monitor", "Monitor", "Worker check-in and the upload lock."],
  ["/tools", "Tools", "The free local tools this desk can use."],
];

export default async function AdvancedPage() {
  const desk = await pageDesk();
  if (!desk) return <DeskLocked />;

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Advanced settings</h1>
        <p className="mt-2 text-sm leading-6 text-muted">The six tabs run the daily kids video. These pages keep the channel, worker, upload lock, and the earlier Shorts form.</p>
      </div>
      <ul className="divide-y divide-line rounded-2xl border border-line bg-white">
        {LINKS.map(([href, label, detail]) => (
          <li key={href}>
            <Link href={href} className="block px-4 py-4 hover:bg-[#faf9f6]">
              <span className="font-medium">{label}</span>
              <span className="mt-1 block text-sm text-muted">{detail}</span>
            </Link>
          </li>
        ))}
      </ul>
      <GenerateForm />
    </div>
  );
}
