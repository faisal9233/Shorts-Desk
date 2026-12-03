"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { deskFetch } from "@/lib/desk-fetch";
import { MAX_DAILY_TARGET } from "@/lib/shorts/types";

export function ChannelForm() {
  const router = useRouter();
  const [name, setName] = useState("");
  const [niche, setNiche] = useState("");
  const [message, setMessage] = useState("");

  async function onSubmit(event: React.FormEvent) {
    event.preventDefault();
    const response = await deskFetch("/api/channels", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, niche }),
    });
    const body = (await response.json()) as { message: string };
    setMessage(body.message);
    setName("");
    setNiche("");
    router.refresh();
  }

  return (
    <form onSubmit={onSubmit} className="space-y-3">
      <Input value={name} onChange={(event) => setName(event.target.value)} placeholder="Channel name" required />
      <Input value={niche} onChange={(event) => setNiche(event.target.value)} placeholder="Niche" required />
      <Button type="submit">Add standby channel</Button>
      {message ? <p className="text-sm text-muted">{message}</p> : null}
    </form>
  );
}

export function DailyTargetForm({ channelId, target }: { channelId: string; target: number }) {
  const router = useRouter();
  const [value, setValue] = useState(String(target));
  const [message, setMessage] = useState("");

  async function onSubmit(event: React.FormEvent) {
    event.preventDefault();
    const response = await deskFetch(`/api/channels/${channelId}/target`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ dailyTarget: Number(value) }),
    });
    const body = (await response.json()) as { message: string };
    setMessage(body.message);
    router.refresh();
  }

  return (
    <form onSubmit={onSubmit} className="flex flex-wrap items-end gap-2">
      <label className="text-xs text-muted">
        Daily Video Target
        <Input className="mt-1 w-24" type="number" min={1} max={MAX_DAILY_TARGET} step={1} value={value} onChange={(event) => setValue(event.target.value)} required />
      </label>
      <Button type="submit" variant="secondary" size="sm">
        Save target
      </Button>
      {message ? <p className="w-full text-xs text-muted">{message}</p> : null}
    </form>
  );
}

export function ActivateButton({ channelId, disabled }: { channelId: string; disabled: boolean }) {
  const router = useRouter();
  const [replacePilot, setReplacePilot] = useState(false);
  const [message, setMessage] = useState("");

  async function activate() {
    const response = await deskFetch(`/api/channels/${channelId}/activate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ replacePilot }),
    });
    const body = (await response.json()) as { message: string };
    setMessage(body.message);
    router.refresh();
  }

  return (
    <div className="space-y-2">
      <label className="flex items-center gap-2 text-xs text-muted">
        <input type="checkbox" checked={replacePilot} onChange={(event) => setReplacePilot(event.target.checked)} />
        Replace the current pilot
      </label>
      <Button type="button" variant="secondary" size="sm" disabled={disabled} onClick={activate}>
        Make pilot
      </Button>
      {message ? <p className="text-xs text-muted">{message}</p> : null}
    </div>
  );
}
