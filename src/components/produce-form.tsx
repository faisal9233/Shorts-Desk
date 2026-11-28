"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { deskFetch } from "@/lib/desk-fetch";
import { ANGLES, type Angle } from "@/lib/shorts/types";

export function ProduceForm({
  channels,
  queueOnly = false,
}: {
  channels: Array<{ id: string; name: string; activation: string }>;
  queueOnly?: boolean;
}) {
  const router = useRouter();
  const pilot = channels.find((channel) => channel.activation === "pilot");
  const [channelId, setChannelId] = useState(pilot?.id || "");
  const [topic, setTopic] = useState("");
  const [sourceNotes, setSourceNotes] = useState("");
  const [angle, setAngle] = useState<Angle | "">("");
  const [message, setMessage] = useState("");
  const [pending, setPending] = useState(false);

  async function onSubmit(event: React.FormEvent) {
    event.preventDefault();
    setPending(true);
    setMessage(queueOnly ? "Sending the note to the laptop queue." : "Rendering on this machine. A Short usually takes under a minute.");
    const response = await deskFetch("/api/produce", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ channelId, topic, sourceNotes, angle: angle || undefined }),
    });
    const body = (await response.json()) as { ok: boolean; message: string; videoId?: string };
    setPending(false);
    setMessage(body.message);
    if (body.videoId) router.push(`/videos/${body.videoId}`);
    else router.refresh();
  }

  return (
    <form onSubmit={onSubmit} className="space-y-4">
      <label className="block text-sm">
        <span className="mb-1 block text-muted">Channel</span>
        <select
          className="h-10 w-full rounded-xl border border-line bg-[#14120e] px-3 text-sm"
          value={channelId}
          onChange={(event) => setChannelId(event.target.value)}
        >
          {channels.map((channel) => (
            <option key={channel.id} value={channel.id}>
              {channel.name} · {channel.activation}
            </option>
          ))}
        </select>
      </label>
      <label className="block text-sm">
        <span className="mb-1 block text-muted">Topic</span>
        <Input value={topic} onChange={(event) => setTopic(event.target.value)} placeholder="why a kettle lid rattles before the boil" required />
      </label>
      <label className="block text-sm">
        <span className="mb-1 block text-muted">Your observation or source note</span>
        <Textarea
          value={sourceNotes}
          onChange={(event) => setSourceNotes(event.target.value)}
          placeholder="At least 40 characters of something you actually noticed or read. The desk will not invent facts."
          required
        />
      </label>
      <label className="block text-sm">
        <span className="mb-1 block text-muted">Angle</span>
        <select
          className="h-10 w-full rounded-xl border border-line bg-[#14120e] px-3 text-sm"
          value={angle}
          onChange={(event) => setAngle(event.target.value as Angle | "")}
        >
          <option value="">Choose from the note</option>
          {ANGLES.map((item) => (
            <option key={item} value={item}>
              {item.replace("_", " ")}
            </option>
          ))}
        </select>
      </label>
      <Button type="submit" disabled={pending || !channelId}>
        {pending ? (queueOnly ? "Queuing…" : "Rendering…") : queueOnly ? "Queue Short" : "Render Short"}
      </Button>
      {message ? <p className="text-sm leading-6 text-muted">{message}</p> : null}
    </form>
  );
}

export function TopicQueueForm({ channelId }: { channelId: string }) {
  const router = useRouter();
  const [topic, setTopic] = useState("");
  const [sourceNotes, setSourceNotes] = useState("");
  const [message, setMessage] = useState("");

  async function onSubmit(event: React.FormEvent) {
    event.preventDefault();
    const response = await deskFetch("/api/topics", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ channelId, topic, sourceNotes }),
    });
    const body = (await response.json()) as { message: string };
    setMessage(body.message);
    setTopic("");
    setSourceNotes("");
    router.refresh();
  }

  return (
    <form onSubmit={onSubmit} className="space-y-3">
      <Input value={topic} onChange={(event) => setTopic(event.target.value)} placeholder="Topic for a later local run" required />
      <Textarea value={sourceNotes} onChange={(event) => setSourceNotes(event.target.value)} placeholder="The observation the scheduler should use" required />
      <Button type="submit" variant="secondary" disabled={!channelId}>
        Queue for the scheduler
      </Button>
      {message ? <p className="text-sm text-muted">{message}</p> : null}
    </form>
  );
}
