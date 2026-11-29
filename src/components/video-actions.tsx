"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { deskFetch } from "@/lib/desk-fetch";

export function VideoActions({ videoId }: { videoId: string }) {
  const router = useRouter();
  const [message, setMessage] = useState("");
  const [pending, setPending] = useState<"recheck" | "publish" | null>(null);

  async function run(path: string, key: "recheck" | "publish") {
    setPending(key);
    const response = await deskFetch(path, { method: "POST" });
    const body = (await response.json()) as { message: string };
    setMessage(body.message);
    setPending(null);
    router.refresh();
  }

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap gap-2">
        <Button type="button" variant="secondary" disabled={pending !== null} onClick={() => run(`/api/videos/${videoId}/recheck`, "recheck")}>
          {pending === "recheck" ? "Rechecking…" : "Recheck"}
        </Button>
        <Button type="button" disabled={pending !== null} onClick={() => run(`/api/videos/${videoId}/publish`, "publish")}>
          {pending === "publish" ? "Checking the gate…" : "Run publishing gate"}
        </Button>
      </div>
      {message ? <p className="text-sm leading-6 text-muted">{message}</p> : null}
    </div>
  );
}

export function SchedulerButton() {
  const router = useRouter();
  const [message, setMessage] = useState("");
  const [pending, setPending] = useState(false);

  async function run() {
    setPending(true);
    setMessage("Looking for one queued topic. This can take a minute if a Short is rendered.");
    const response = await deskFetch("/api/scheduler/tick", { method: "POST" });
    const body = (await response.json()) as { message: string };
    setMessage(body.message);
    setPending(false);
    router.refresh();
  }

  return (
    <div className="space-y-2">
      <Button type="button" variant="secondary" disabled={pending} onClick={run}>
        {pending ? "Working…" : "Run due local job"}
      </Button>
      {message ? <p className="text-sm text-muted">{message}</p> : null}
    </div>
  );
}

export function ArmForm({ armed }: { armed: boolean }) {
  const router = useRouter();
  const [confirm, setConfirm] = useState("");
  const [message, setMessage] = useState("");

  async function onSubmit(event: React.FormEvent) {
    event.preventDefault();
    const response = await deskFetch("/api/settings/uploads", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ confirm }),
    });
    const body = (await response.json()) as { message: string };
    setMessage(body.message);
    setConfirm("");
    router.refresh();
  }

  return (
    <form onSubmit={onSubmit} className="space-y-3">
      <p className="text-sm leading-6 text-muted">
        Auto-publishing is {armed ? "on" : "off"}. It stays off until you connect the YouTube channel once and type the confirmation. An upload is private and marked as synthetic media. The daily run does not ask you to authorize again.
      </p>
      <input
        className="h-10 w-full rounded-xl border border-line bg-white px-3 text-sm"
        value={confirm}
        onChange={(event) => setConfirm(event.target.value)}
        placeholder={armed ? "Type LOCK UPLOADS" : "Type ARM UPLOADS"}
      />
      <Button type="submit" variant="secondary">
        Update upload lock
      </Button>
      {message ? <p className="text-sm text-muted">{message}</p> : null}
    </form>
  );
}
