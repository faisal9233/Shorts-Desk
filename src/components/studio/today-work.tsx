"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { deskFetch } from "@/lib/desk-fetch";
import { AGENT_BY_ID, type AgentId, type StepStatus } from "@/lib/studio/agents";
import type { WhyTodayView } from "@/lib/why/engine";
import { minutesText, ProgressBar, StepBadge } from "./bits";
import { WhyWork } from "./why-work";

export type TodayView = {
  dayKey: string;
  run: { id: string; status: string; report: string; topicNo: number } | null;
  topic: { no: number; title: string; category: string; learn: string; friend: string } | null;
  steps: Array<{ agent: AgentId; status: StepStatus; message: string }> | null;
  progress: { percent: number; minutesLeft: number; minutesTotal: number };
};

export function TodayWork({ initial, why }: { initial: TodayView; why: WhyTodayView }) {
  const [today, setToday] = useState(initial);
  const [whyView, setWhyView] = useState<WhyTodayView | null>(null);
  const whyStarted = Boolean((whyView || why).run);
  const [pending, setPending] = useState(false);
  const [notice, setNotice] = useState("");

  async function start() {
    setPending(true);
    setNotice("");
    const response = await deskFetch("/api/studio/start", { method: "POST" });
    const body = (await response.json().catch(() => null)) as { message?: string; today?: TodayView; why?: WhyTodayView } | null;
    setPending(false);
    setNotice(body?.message || "Today's work could not be started.");
    if (body?.today) setToday(body.today);
    if (body?.why) setWhyView(body.why);
  }

  const working = Boolean(today.run && today.run.status !== "published");
  useEffect(() => {
    if (!working) return;
    const timer = setInterval(async () => {
      const response = await deskFetch("/api/studio/today");
      const body = (await response.json().catch(() => null)) as { today?: TodayView } | null;
      if (body?.today) setToday(body.today);
    }, 15000);
    return () => clearInterval(timer);
  }, [working]);

  const done = today.run?.status === "published";
  const bothStarted = Boolean(today.run) && whyStarted;
  return (
    <>
    <section className="space-y-5 rounded-3xl border border-line bg-white p-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.18em] text-muted">Faisal and Bunny · {today.dayKey}</p>
          <h2 className="mt-1 text-2xl font-semibold tracking-tight">
            {today.topic ? `#${today.topic.no} ${today.topic.title}` : "All topics are finished"}
          </h2>
          {today.topic ? (
            <p className="mt-1 text-sm text-muted">
              {today.topic.category} · Faisal + {today.topic.friend}
            </p>
          ) : null}
        </div>
        <Button onClick={start} disabled={pending || bothStarted} className="h-12 px-6 text-base">
          {pending ? "Starting…" : bothStarted ? (done ? "Today's videos are started" : "Today's work is running") : "Start Today Work (both channels)"}
        </Button>
      </div>
      {notice ? <p className="text-sm text-muted">{notice}</p> : null}

      <div className="space-y-2">
        <div className="flex flex-wrap justify-between gap-2 text-sm">
          <span className="font-medium">Processing: {today.progress.percent}% complete</span>
          <span className="text-muted">{100 - today.progress.percent}% left</span>
        </div>
        <ProgressBar percent={today.progress.percent} />
        <p className="text-sm text-muted">
          Time: today&apos;s video takes about {minutesText(today.progress.minutesTotal)} of work.{" "}
          {today.run ? `About ${minutesText(today.progress.minutesLeft)} left.` : "Press Start Today Work to begin."}
        </p>
      </div>

      {today.steps ? (
        <ol className="divide-y divide-line rounded-2xl border border-line">
          {today.steps.map((step) => (
            <li key={step.agent} className="flex items-start justify-between gap-3 px-4 py-3 text-sm">
              <div>
                <p className="font-medium">{AGENT_BY_ID.get(step.agent)?.name}</p>
                <p className="text-muted">{step.message || "Waiting for its turn."}</p>
              </div>
              <StepBadge status={step.status} />
            </li>
          ))}
        </ol>
      ) : null}

      <div className="space-y-2 border-t border-line pt-5">
        <h3 className="text-lg font-semibold">Head Agent report</h3>
        {today.run?.report ? (
          <pre className="whitespace-pre-wrap rounded-2xl bg-[#f6f4ef] p-4 font-sans text-sm leading-6">{today.run.report}</pre>
        ) : (
          <p className="text-sm text-muted">No report yet today. The Head Agent writes it as soon as today&apos;s work starts.</p>
        )}
      </div>
    </section>
    {/* A new view from the Start button remounts the card with it. */}
    <WhyWork key={whyView ? `started-${whyView.run?.id || "none"}` : "initial"} initial={whyView || why} />
    </>
  );
}
