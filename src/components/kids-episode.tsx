"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { deskFetch } from "@/lib/desk-fetch";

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
  scenes: Array<{ action: string; narration: string; seconds: number }>;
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
};

export function KidsEpisode({ initial }: { initial: KidsEpisodeCard }) {
  const [episode, setEpisode] = useState(initial);
  const [pending, setPending] = useState(false);
  const [notice, setNotice] = useState("");

  async function prepare() {
    setPending(true);
    setNotice("");
    const response = await deskFetch("/api/kids/episode", { method: "POST" });
    const body = (await response.json().catch(() => null)) as { ok?: boolean; message?: string; episode?: KidsEpisodeCard } | null;
    setPending(false);
    setNotice(body?.message || "Today's episode could not be prepared.");
    if (body?.episode) setEpisode(body.episode);
  }

  const waiting = episode.productionStatus === "queued" || episode.productionStatus === "rendering" || episode.productionStatus === "validated";

  useEffect(() => {
    if (episode.productionStatus !== "queued" && episode.productionStatus !== "rendering") return;
    const timer = setInterval(async () => {
      const response = await deskFetch("/api/kids/episode");
      const body = (await response.json().catch(() => null)) as { episode?: KidsEpisodeCard } | null;
      if (body?.episode) setEpisode(body.episode);
    }, 15000);
    return () => clearInterval(timer);
  }, [episode.productionStatus]);

  return (
    <section className="space-y-5 rounded-3xl border border-line bg-white p-5 sm:p-6">
      <div className="space-y-2">
        <p className="text-sm text-muted">{episode.dayKey}</p>
        <h2 className="text-2xl font-semibold tracking-tight">{episode.ready ? episode.title : "Today's garden episode"}</h2>
        <p className="text-sm leading-6 text-muted">
          {episode.ready ? episode.summary : "One original five-minute story, with Bunny in the garden. This page queues it. The laptop renders it."}
        </p>
      </div>
      <Button type="button" className="h-12 w-full text-base sm:w-auto sm:px-8" disabled={pending || waiting} onClick={prepare}>
        {pending ? "Queuing…" : episode.productionStatus === "validated" ? "Today's episode is complete" : waiting ? "Waiting for the laptop" : "Make today's episode"}
      </Button>
      <p className="text-sm leading-6 text-muted" role="status">{notice || episode.render}</p>
      <p className="text-sm leading-6 text-muted">{episode.hostCheck}</p>
      {episode.workerCommit ? <p className="text-sm leading-6 text-muted">Laptop commit {episode.workerCommit.slice(0, 12)}</p> : null}
      {episode.updateMessage ? <p className="text-sm leading-6 text-muted">{episode.updateMessage}</p> : null}
      <dl className="grid gap-3 text-sm sm:grid-cols-2">
        <div>
          <dt className="text-muted">Stage</dt>
          <dd>{episode.stageLabel}</dd>
        </div>
        <div>
          <dt className="text-muted">Picture</dt>
          <dd>1920 × 1080, 24 fps, {episode.seconds} seconds</dd>
        </div>
        <div>
          <dt className="text-muted">Frames</dt>
          <dd>{episode.framesDone} of {episode.frames}</dd>
        </div>
        <div>
          <dt className="text-muted">YouTube</dt>
          <dd>Off</dd>
        </div>
        <div>
          <dt className="text-muted">Narration</dt>
          <dd>{episode.mouth}</dd>
        </div>
        <div>
          <dt className="text-muted">If a render stops</dt>
          <dd>{episode.recovery}</dd>
        </div>
        <div>
          <dt className="text-muted">Music</dt>
          <dd>{episode.music === "ready" ? "The laptop mixes Piper narration, original music, and effects when the render starts." : "Music is written when the episode is prepared."}</dd>
        </div>
      </dl>
      {episode.characters.length ? <p className="text-sm text-muted">Characters: {episode.characters.join(", ")}.</p> : null}
      {episode.scenes.length ? (
        <ol className="space-y-2 text-sm leading-6">
          {episode.scenes.map((scene) => (
            <li key={`${scene.action}-${scene.narration}`} className="rounded-2xl bg-[#faf9f6] px-4 py-3">
              <span className="font-medium capitalize">{scene.action}</span>
              <span className="mt-1 block text-muted">{scene.narration}</span>
            </li>
          ))}
        </ol>
      ) : null}
    </section>
  );
}
