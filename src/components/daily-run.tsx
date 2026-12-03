"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { DailyTargetForm } from "@/components/channel-form";
import { ResetVideosButton } from "@/components/reset-videos";
import { Button } from "@/components/ui/button";
import { deskFetch } from "@/lib/desk-fetch";
import { INSTALLER_VERSION } from "@/lib/shorts/installer";

export type DailyRunView = {
  dayKey: string;
  batchId: string | null;
  channelId: string | null;
  channelName: string | null;
  dailyTarget: number;
  publishedToday: number;
  keptToday: number;
  targetReached: boolean;
  targetNote: string;
  status: "idle" | "queued" | "creating" | "finished";
  total: number;
  done: number;
  failed: number;
  uploaded: number;
  generatedToday: number;
  ready: number;
  queued: number;
  failedCount: number;
  uploadedTotal: number;
  workerOnline: boolean;
  workerLabel: "Running" | "Reconnecting" | "Offline";
  workerDetail: string;
  youtubeConnected: boolean;
  youtubeLabel: "Connected" | "Reauthorization required" | "Not connected yet";
  youtubeDetail: string;
  storageWarning: string;
  autoPublish: boolean;
  message: string;
  items: Array<{
    id: string;
    topic: string;
    jobStatus: string;
    title: string | null;
    videoId: string | null;
    videoStatus: string | null;
    error: string | null;
    youtubeUrl: string | null;
  }>;
};

export function DailyRun({ initial }: { initial: DailyRunView }) {
  const router = useRouter();
  const [run, setRun] = useState(initial);
  const [pending, setPending] = useState(false);
  const [notice, setNotice] = useState("");

  useEffect(() => {
    if (!run.batchId || run.status === "finished" || run.status === "idle") return;
    let stopped = false;
    async function tick() {
      const response = await deskFetch("/api/daily");
      const body = (await response.json()) as { run?: DailyRunView };
      if (!stopped && body.run) setRun(body.run);
    }
    const timer = setInterval(() => void tick(), 5000);
    return () => {
      stopped = true;
      clearInterval(timer);
    };
  }, [run.batchId, run.status]);

  async function start() {
    setPending(true);
    setNotice("");
    const response = await deskFetch("/api/daily", { method: "POST" });
    const body = (await response.json().catch(() => null)) as { ok?: boolean; message?: string; run?: DailyRunView } | null;
    setPending(false);
    setNotice(body?.message || (response.ok ? "" : "The daily run did not start."));
    if (body?.run) setRun(body.run);
    router.refresh();
  }

  const active = run.status === "queued" || run.status === "creating";

  return (
    <div className="space-y-6">
      <Button type="button" className="h-12 w-full text-base sm:w-auto sm:px-8" disabled={pending || active || run.status === "finished"} onClick={start}>
        {pending ? "Starting…" : run.status === "finished" ? "Today's run is done" : active ? "Today's run is active" : "Start Daily AI Run"}
      </Button>
      <p className="text-sm leading-6 text-muted" role="status">
        {notice || run.message}
      </p>
      {run.channelId ? (
        <div className="rounded-2xl border border-line bg-white px-4 py-4">
          <DailyTargetForm channelId={run.channelId} target={run.dailyTarget} />
          <p className="mt-2 text-xs leading-5 text-muted">
            {run.targetNote} Failed and cancelled videos are not counted as generated. Changing this number does not publish anything and does not raise YouTube&apos;s upload quota.
          </p>
        </div>
      ) : null}
      <div className="grid gap-3 text-sm sm:grid-cols-3">
        <Count label="Daily Video Target" value={String(run.dailyTarget)} />
        <Count label="Generated today" value={String(run.generatedToday)} />
        <Count label="Videos ready" value={String(run.ready)} />
        <Count label="Videos queued" value={String(run.queued)} />
        <Count label="Failed jobs" value={String(run.failedCount)} />
        <Count label="Uploaded videos" value={String(run.uploadedTotal)} />
      </div>
      <ResetVideosButton />
      {run.storageWarning ? <p className="rounded-2xl border border-bad bg-white px-4 py-3 text-sm leading-6 text-bad">{run.storageWarning}</p> : null}
      <div className="grid gap-3 text-sm sm:grid-cols-3">
        <Status label="YouTube connection" value={run.youtubeLabel} href="/channels" />
        <Status label="Laptop worker" value={run.workerLabel} href="/monitor" />
        <Status label="Auto-publishing" value={run.autoPublish ? "On" : "Off"} href="/monitor" />
      </div>
      <p className="text-xs leading-5 text-muted">{run.youtubeDetail} {run.workerDetail}</p>
      <div className="rounded-2xl border border-line bg-white px-4 py-4 text-sm leading-6">
        <a className="font-medium underline" href="/api/worker/installer">
          Download installer {INSTALLER_VERSION}
        </a>
        <p className="mt-1 text-muted">Open Install-Shorts-Desk-{INSTALLER_VERSION}.cmd once. If Windows asks, choose Keep. The window starts with “Shorts Desk installer {INSTALLER_VERSION}”.</p>
      </div>
      {run.total > 0 ? (
        <section className="space-y-3">
          <div className="flex items-center justify-between text-sm">
            <p className="font-medium">
              {run.done} of {run.total} finished
              {run.failed ? ` · ${run.failed} need attention` : ""}
              {run.uploaded ? ` · ${run.uploaded} on YouTube` : ""}
            </p>
            <Link href="/reports" className="text-muted hover:text-foreground">
              Report
            </Link>
          </div>
          <ul className="divide-y divide-line rounded-2xl border border-line bg-white">
            {run.items.map((item) => (
              <li key={item.id} className="space-y-1 px-4 py-3">
                <div className="flex items-start justify-between gap-3">
                  <p className="font-medium">{item.title || item.topic}</p>
                  <span className="shrink-0 text-xs uppercase tracking-[0.12em] text-muted">{labelFor(item)}</span>
                </div>
                {item.error ? <p className="text-sm text-bad">{item.error}</p> : null}
                {item.youtubeUrl ? (
                  <a className="text-sm text-foreground underline" href={item.youtubeUrl}>
                    {item.youtubeUrl}
                  </a>
                ) : null}
              </li>
            ))}
          </ul>
        </section>
      ) : null}
    </div>
  );
}

function Count({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-line bg-white px-4 py-3">
      <span className="block text-xs uppercase tracking-[0.14em] text-muted">{label}</span>
      <span className="mt-1 block text-lg font-medium">{value}</span>
    </div>
  );
}

function Status({ label, value, href }: { label: string; value: string; href: string }) {
  return (
    <Link href={href} className="rounded-2xl border border-line bg-white px-4 py-3 hover:bg-[#faf9f6]">
      <span className="block text-xs uppercase tracking-[0.14em] text-muted">{label}</span>
      <span className="mt-1 block font-medium">{value}</span>
    </Link>
  );
}

function labelFor(item: DailyRunView["items"][number]) {
  if (item.videoStatus === "published") return "On YouTube";
  if (item.videoStatus === "failed" || item.error) return "Needs attention";
  if (item.videoStatus === "approved") return "Video ready";
  if (item.jobStatus === "claimed") return "Creating";
  if (item.jobStatus === "pending") return "Queued";
  return item.videoStatus || item.jobStatus;
}
