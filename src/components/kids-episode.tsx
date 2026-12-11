"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { deskFetch } from "@/lib/desk-fetch";

type PipelineItem = { key: string; label: string; status: "waiting" | "running" | "done" | "failed"; detail: string };
type HistoryItem = { dayKey: string; id: string; title: string; titleHi: string; stage: string; status: string; seconds: number; outputPath: string };

export type KidsEpisodeCard = {
  ready: boolean;
  dayKey: string;
  id: string;
  title: string;
  summary: string;
  stage: string;
  stageLabel: string;
  frames: number;
  framesDone: number;
  seconds: number;
  upload: false;
  duplicate: boolean;
  scenes: Array<{ action: string; narration: string; seconds: number; camera?: string }>;
  characters: string[];
  narration: "script-ready";
  music: "ready" | "missing";
  mouth: string;
  recovery: string;
  render: string;
  productionStatus: string;
  hostCheck: string;
  workerCommit?: string;
  updateMessage?: string;
  measuredLength?: boolean;
  titleHi?: string;
  language?: string;
  moralHi?: string;
  resolution?: string;
  outputPath?: string;
  quality?: string;
  voice?: { engine: string; license: string; commercialUse: boolean } | null;
  checks?: Array<{ name: string; ok: boolean; detail: string }>;
  error?: string;
  pipeline?: PipelineItem[];
  history?: HistoryItem[];
};

const STATUS_STYLE: Record<PipelineItem["status"], string> = {
  done: "bg-[#e8f5e9] text-[#1b5e20]",
  running: "bg-[#fff8e1] text-[#8d6e00]",
  failed: "bg-[#fdecea] text-[#a12622]",
  waiting: "bg-[#f1f0ec] text-muted",
};

const STATUS_WORD: Record<PipelineItem["status"], string> = { done: "Done", running: "Working", failed: "Problem", waiting: "Waiting" };

function minutes(seconds: number) {
  const whole = Math.round(seconds);
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, "0")}`;
}

export function KidsEpisode({ initial }: { initial: KidsEpisodeCard }) {
  const [episode, setEpisode] = useState(initial);
  const [pending, setPending] = useState(false);
  const [notice, setNotice] = useState("");

  async function start() {
    setPending(true);
    setNotice("");
    const response = await deskFetch("/api/kids/episode", { method: "POST" });
    const body = (await response.json().catch(() => null)) as { ok?: boolean; message?: string; episode?: KidsEpisodeCard } | null;
    setPending(false);
    setNotice(body?.message || "Today's run could not be started.");
    if (body?.episode) setEpisode(body.episode);
  }

  const busy = episode.productionStatus === "queued" || episode.productionStatus === "rendering";
  const done = episode.productionStatus === "validated";

  useEffect(() => {
    if (!busy) return;
    const timer = setInterval(async () => {
      const response = await deskFetch("/api/kids/episode");
      const body = (await response.json().catch(() => null)) as { episode?: KidsEpisodeCard } | null;
      if (body?.episode) setEpisode(body.episode);
    }, 15000);
    return () => clearInterval(timer);
  }, [busy]);

  const percent = episode.frames ? Math.min(100, Math.round((episode.framesDone / episode.frames) * 100)) : 0;

  return (
    <section className="space-y-5 rounded-3xl border border-line bg-white p-5 sm:p-6">
      <div className="space-y-2">
        <p className="text-sm text-muted">{episode.dayKey} · {episode.stageLabel}</p>
        {episode.titleHi ? <h2 className="text-2xl font-semibold tracking-tight" lang="hi">{episode.titleHi}</h2> : null}
        <h2 className={episode.titleHi ? "text-lg text-muted" : "text-2xl font-semibold tracking-tight"}>{episode.ready ? episode.title : "Today's Hindi story episode"}</h2>
        <p className="text-sm leading-6 text-muted">
          {episode.ready ? episode.summary : "One original 5 to 10 minute Hindi story with Bunny, Pip, Momo, and Lulu. This page queues it; the Windows laptop narrates, animates, and checks it."}
        </p>
        {episode.moralHi ? <p className="text-sm" lang="hi">सीख: {episode.moralHi}</p> : null}
      </div>
      <Button type="button" className="h-12 w-full text-base font-semibold tracking-wide sm:w-auto sm:px-8" disabled={pending || busy || done} onClick={start}>
        {pending ? "Starting…" : done ? "Today's episode is complete" : busy ? "The laptop is working on today's run" : "START DAILY AI RUN"}
      </Button>
      <p className="text-sm leading-6 text-muted" role="status">{notice || episode.render}</p>
      {episode.error ? <p className="rounded-2xl bg-[#fdecea] px-4 py-3 text-sm leading-6 text-[#a12622]">{episode.error}</p> : null}

      {episode.pipeline?.length ? (
        <ul className="grid gap-2 text-sm sm:grid-cols-2" aria-label="Today's run">
          {episode.pipeline.map((item) => (
            <li key={item.key} className="rounded-2xl bg-[#faf9f6] px-4 py-3">
              <div className="flex items-center justify-between gap-3">
                <span className="font-medium">{item.label}</span>
                <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${STATUS_STYLE[item.status]}`}>{STATUS_WORD[item.status]}</span>
              </div>
              {item.detail ? <span className="mt-1 block break-words text-muted" lang={item.key === "story" ? "hi" : undefined}>{item.detail}</span> : null}
            </li>
          ))}
        </ul>
      ) : null}

      <div className="space-y-1">
        <div className="flex justify-between text-sm text-muted">
          <span>Frames {episode.framesDone} of {episode.frames}</span>
          <span>{percent}%</span>
        </div>
        <div className="h-2 overflow-hidden rounded-full bg-[#f1f0ec]">
          <div className="h-full rounded-full bg-[#4caf50]" style={{ width: `${percent}%` }} />
        </div>
      </div>

      <dl className="grid gap-3 text-sm sm:grid-cols-2">
        <div>
          <dt className="text-muted">Duration</dt>
          <dd>{minutes(episode.seconds)} {episode.measuredLength ? "(measured narration)" : "(estimate until the laptop narrates it)"}</dd>
        </div>
        <div>
          <dt className="text-muted">Picture</dt>
          <dd>{episode.resolution ?? "1920 × 1080, 24 fps"}</dd>
        </div>
        <div>
          <dt className="text-muted">Output</dt>
          <dd className="break-all">{episode.outputPath || "Saved on the laptop in data\\kids-episodes when it passes every check."}</dd>
        </div>
        <div>
          <dt className="text-muted">YouTube</dt>
          <dd>Off. Nothing is uploaded.</dd>
        </div>
        <div>
          <dt className="text-muted">Narration voice</dt>
          <dd>
            {episode.voice
              ? `${({ kokoro: "Kokoro Hindi", piper: "Piper Hindi" } as Record<string, string>)[episode.voice.engine] ?? "espeak-ng Hindi"}. Licence: ${episode.voice.license}.${episode.voice.commercialUse ? "" : " Not for a monetized channel."}`
              : "Kokoro Hindi voices (Apache 2.0, commercial use allowed) when installed; otherwise Piper Hindi (CC BY-NC-SA 4.0, non-commercial)."}
          </dd>
        </div>
        <div>
          <dt className="text-muted">If a render stops</dt>
          <dd>{episode.recovery}</dd>
        </div>
      </dl>
      <p className="text-sm leading-6 text-muted">{episode.hostCheck}</p>
      {episode.workerCommit ? <p className="text-sm leading-6 text-muted">Laptop commit {episode.workerCommit.slice(0, 12)}</p> : null}
      {episode.updateMessage ? <p className="text-sm leading-6 text-muted">{episode.updateMessage}</p> : null}

      {episode.checks?.length ? (
        <details className="text-sm">
          <summary className="cursor-pointer font-medium">Final video checks ({episode.checks.filter((check) => check.ok).length}/{episode.checks.length} passed)</summary>
          <ul className="mt-2 space-y-1">
            {episode.checks.map((check) => (
              <li key={check.name} className={check.ok ? "text-muted" : "text-[#a12622]"}>
                {check.ok ? "✓" : "✗"} {check.name}: {check.detail}
              </li>
            ))}
          </ul>
        </details>
      ) : null}

      {episode.scenes.length ? (
        <details className="text-sm">
          <summary className="cursor-pointer font-medium">Script ({episode.scenes.length} scenes)</summary>
          <ol className="mt-2 space-y-2 leading-6">
            {episode.scenes.map((scene, index) => (
              <li key={`${index}-${scene.narration.slice(0, 24)}`} className="rounded-2xl bg-[#faf9f6] px-4 py-3">
                <span className="font-medium capitalize">{scene.camera ?? scene.action}</span>
                <span className="mt-1 block text-muted" lang={episode.language === "hi" ? "hi" : undefined}>{scene.narration}</span>
              </li>
            ))}
          </ol>
        </details>
      ) : null}

      {episode.history?.length ? (
        <details className="text-sm">
          <summary className="cursor-pointer font-medium">History</summary>
          <ul className="mt-2 space-y-1">
            {episode.history.map((item) => (
              <li key={item.dayKey} className="flex flex-wrap justify-between gap-2 border-b border-line py-1.5">
                <span>
                  {item.dayKey} · <span lang="hi">{item.titleHi || item.title}</span>
                </span>
                <span className="text-muted">
                  {item.status} · {minutes(item.seconds)}{item.outputPath ? ` · ${item.outputPath}` : ""}
                </span>
              </li>
            ))}
          </ul>
        </details>
      ) : null}
    </section>
  );
}
