"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { deskFetch } from "@/lib/desk-fetch";
import type { WhyTodayView } from "@/lib/why/engine";
import { ProgressBar, StepBadge } from "./bits";

/** Dunya Ki Sair's day on the Home page: progress, each agent's line, and the owner's OK before the upload. */
export function WhyWork({ initial, kidsBusy }: { initial: WhyTodayView; kidsBusy: boolean }) {
  const [why, setWhy] = useState(initial);
  const [notice, setNotice] = useState("");
  const [pending, setPending] = useState(false);

  const working = Boolean(why.run && why.run.status !== "published");
  useEffect(() => {
    if (!working) return;
    const timer = setInterval(async () => {
      const response = await deskFetch("/api/why/today");
      const body = (await response.json().catch(() => null)) as { why?: WhyTodayView } | null;
      if (body?.why) setWhy(body.why);
    }, 20000);
    return () => clearInterval(timer);
  }, [working]);

  async function post(url: string, body: unknown) {
    setPending(true);
    setNotice("");
    const response = await deskFetch(url, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
    const json = (await response.json().catch(() => null)) as { message?: string; why?: WhyTodayView } | null;
    setPending(false);
    setNotice(json?.message || "That did not work. Try again.");
    if (json?.why) setWhy(json.why);
  }

  const started = Boolean(why.run);
  const waitingForOk = why.run?.status === "made" && !why.run.approved && !why.autoPublish;
  return (
    <section className="space-y-5 rounded-3xl border border-line bg-white p-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.18em] text-muted">Dunya Ki Sair · {why.dayKey}</p>
          <h2 className="mt-1 text-2xl font-semibold tracking-tight">{why.topic ? `#${why.topic.no} ${why.topic.title}` : "All topics are finished"}</h2>
          {why.topic ? (
            <p className="mt-1 text-sm text-muted">
              {why.topic.titleUr ? <span dir="rtl" lang="ur">{why.topic.titleUr}</span> : null}
              {why.topic.titleUr ? " · " : ""}
              {why.topic.category} · Urdu, voice Alpha · not made for kids
              {why.topic.scriptReady ? "" : " · script not written yet"}
            </p>
          ) : null}
        </div>
        <div className="flex flex-col items-end gap-2 text-sm">
          <Button onClick={() => post("/api/why/start", {})} disabled={pending || started} className="h-12 px-6 text-base">
            {pending ? "Starting…" : started ? (why.run?.status === "published" ? "Today's city video is done" : "City video is being made") : "2. Start City Series"}
          </Button>
          {!started && kidsBusy ? <span className="text-xs text-muted">The kids video is still being made. Press this once it is done.</span> : null}
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={why.autoPublish}
              disabled={pending || (!why.autoPublish && why.approvedCount < 1)}
              onChange={(event) => post("/api/why/auto", { on: event.target.checked })}
            />
            Publish by itself
          </label>
          <span className="text-xs text-muted">{why.approvedCount < 1 ? "Approve the first video to unlock this." : `${why.approvedCount} video(s) approved so far.`}</span>
        </div>
      </div>
      {notice ? <p className="text-sm text-muted">{notice}</p> : null}

      {waitingForOk ? (
        <div className="space-y-2 rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm">
          <p className="font-medium">The video is ready and waiting for your OK.</p>
          <p>
            On the laptop, open <code>data\why-studio\{why.run!.id}\video.mp4</code> and watch it. If it is good, press Approve: it uploads to the Dunya Ki Sair channel and page within about 10 minutes.
          </p>
          <Button onClick={() => post("/api/why/approve", { runId: why.run!.id })} disabled={pending}>
            Approve and publish
          </Button>
        </div>
      ) : null}

      <div className="space-y-2">
        <div className="flex flex-wrap justify-between gap-2 text-sm">
          <span className="font-medium">Processing: {why.progress.percent}% complete</span>
          <span className="text-muted">
            {why.counts.published} published · {why.counts.scriptsWritten} scripts written · {why.counts.topicsPending} of {why.counts.topicsTotal} topics left
          </span>
        </div>
        <ProgressBar percent={why.progress.percent} />
        {why.run?.youtubeUrl ? (
          <p className="text-sm">
            On YouTube:{" "}
            <a className="underline" href={why.run.youtubeUrl} target="_blank" rel="noreferrer">
              {why.run.youtubeUrl}
            </a>
          </p>
        ) : null}
      </div>

      {why.steps ? (
        <ol className="divide-y divide-line rounded-2xl border border-line">
          {why.steps.map((step) => (
            <li key={step.agent} className="flex items-start justify-between gap-3 px-4 py-3 text-sm">
              <div>
                <p className="font-medium">{step.name}</p>
                <p className="text-muted">{step.message || "Waiting for its turn."}</p>
              </div>
              <StepBadge status={step.status} />
            </li>
          ))}
        </ol>
      ) : (
        <p className="text-sm text-muted">Not started today. Press 2. Start City Series after the kids video is done.</p>
      )}
    </section>
  );
}
