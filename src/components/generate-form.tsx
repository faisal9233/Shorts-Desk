"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { deskFetch } from "@/lib/desk-fetch";
import { ANGLES, type Angle } from "@/lib/shorts/types";

type Phase = "idle" | "queued" | "creating" | "ready" | "failed";

const STEPS = ["Queued", "Creating", "Video ready"];

export function GenerateForm() {
  const router = useRouter();
  const [topic, setTopic] = useState("");
  const [sourceNotes, setSourceNotes] = useState("");
  const [angle, setAngle] = useState<Angle | "">("");
  const [phase, setPhase] = useState<Phase>("idle");
  const [message, setMessage] = useState("");
  const [title, setTitle] = useState("");
  const [jobId, setJobId] = useState("");
  const [videoId, setVideoId] = useState("");
  const [playable, setPlayable] = useState(false);

  useEffect(() => {
    if (!jobId || phase === "ready" || phase === "failed" || phase === "idle") return;
    let stopped = false;
    async function poll() {
      const response = await deskFetch(`/api/production/${jobId}`);
      const body = (await response.json()) as {
        ok?: boolean;
        phase?: Phase;
        message?: string;
        title?: string;
        videoId?: string | null;
        playable?: boolean;
      };
      if (stopped || !body.ok || !body.phase) return;
      setPhase(body.phase);
      setMessage(body.message || "");
      setTitle(body.title || "");
      setVideoId(body.videoId || "");
      setPlayable(Boolean(body.playable));
      if (body.phase === "ready" || body.phase === "failed") router.refresh();
    }
    const timer = setInterval(() => void poll(), 4000);
    void poll();
    return () => {
      stopped = true;
      clearInterval(timer);
    };
  }, [jobId, phase, router]);

  async function onSubmit(event: React.FormEvent) {
    event.preventDefault();
    setPhase("creating");
    setMessage("Creating your Short.");
    setTitle("");
    setJobId("");
    setVideoId("");
    setPlayable(false);
    const response = await deskFetch("/api/produce", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        topic,
        sourceNotes: sourceNotes.trim() || undefined,
        angle: angle || undefined,
      }),
    });
    const body = (await response.json()) as { ok: boolean; message: string; jobId?: string; videoId?: string };
    if (!response.ok || !body.ok) {
      setPhase("failed");
      setMessage(body.message || "This Short could not be started.");
      return;
    }
    if (body.jobId) {
      setJobId(body.jobId);
      setPhase("queued");
      setMessage("Your Short is queued. The laptop will create it next.");
      setTopic("");
      setSourceNotes("");
      setAngle("");
      return;
    }
    setPhase("ready");
    setVideoId(body.videoId || "");
    setPlayable(Boolean(body.videoId));
    setMessage(body.videoId ? "Video ready." : body.message);
    setTopic("");
    setSourceNotes("");
    setAngle("");
    router.refresh();
  }

  const stepIndex = phase === "ready" ? 2 : phase === "creating" ? 1 : phase === "queued" ? 0 : -1;
  const pending = phase === "creating" || phase === "queued";

  return (
    <form onSubmit={onSubmit} className="space-y-5">
      <label className="block">
        <span className="sr-only">What should your Short be about?</span>
        <Input
          value={topic}
          onChange={(event) => setTopic(event.target.value)}
          placeholder="Why a kettle lid rattles before the water boils"
          minLength={12}
          maxLength={180}
          required
          className="h-16 rounded-2xl px-5 text-lg"
        />
      </label>
      <Button type="submit" disabled={pending} className="h-12 w-full text-base sm:w-auto sm:px-8">
        {pending ? "Generating…" : "Generate Short"}
      </Button>
      <details className="rounded-2xl border border-line bg-white px-4 py-3">
        <summary className="cursor-pointer text-sm text-muted">Advanced settings</summary>
        <div className="mt-4 space-y-3">
          <p className="text-sm leading-6 text-muted">Leave these empty. Shorts Desk chooses the angle, title, script, and visuals.</p>
          <Textarea
            value={sourceNotes}
            onChange={(event) => setSourceNotes(event.target.value)}
            placeholder="Optional observation. Leave blank to generate one."
          />
          <select
            className="h-10 w-full rounded-xl border border-line bg-white px-3 text-sm"
            value={angle}
            onChange={(event) => setAngle(event.target.value as Angle | "")}
          >
            <option value="">Choose the angle automatically</option>
            {ANGLES.map((item) => (
              <option key={item} value={item}>
                {item.replace("_", " ")}
              </option>
            ))}
          </select>
        </div>
      </details>
      {phase !== "idle" ? (
        <section className="rounded-2xl border border-line bg-white p-5" aria-live="polite">
          {stepIndex >= 0 ? (
            <ol className="flex gap-3 text-xs font-medium uppercase tracking-[0.14em] text-muted">
              {STEPS.map((step, index) => (
                <li key={step} className={index <= stepIndex ? "text-foreground" : undefined}>
                  {step}
                </li>
              ))}
            </ol>
          ) : null}
          <p className={`text-sm font-medium leading-6 ${phase === "failed" ? "text-bad" : "text-foreground"} ${stepIndex >= 0 ? "mt-3" : ""}`} role={phase === "failed" ? "alert" : "status"}>
            {phase === "ready" ? "Video ready" : message}
          </p>
          {phase === "ready" && title ? <p className="mt-1 text-sm text-muted">{title}</p> : null}
          {phase === "ready" && playable && videoId ? (
            <video className="mx-auto mt-4 max-h-[70vh] rounded-2xl bg-black" controls src={`/api/media/${videoId}?kind=video`} poster={`/api/media/${videoId}?kind=thumb`} />
          ) : null}
          {phase === "ready" && !playable ? <p className="mt-2 text-sm leading-6 text-muted">{message}</p> : null}
        </section>
      ) : null}
    </form>
  );
}
