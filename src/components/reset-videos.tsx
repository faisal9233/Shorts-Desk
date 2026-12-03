"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { deskFetch } from "@/lib/desk-fetch";

type Preview = {
  videos: number;
  jobs: number;
  queued: number;
  failed: number;
  files: number;
  youtubeRecords: number;
};

export function ResetVideosButton() {
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const [preview, setPreview] = useState<Preview | null>(null);
  const [phrase, setPhrase] = useState("");
  const [pending, setPending] = useState(false);
  const [report, setReport] = useState("");

  async function openDialog() {
    setReport("");
    setPhrase("");
    const response = await deskFetch("/api/videos/reset");
    const body = (await response.json().catch(() => null)) as { preview?: Preview; message?: string } | null;
    if (!response.ok || !body?.preview) {
      setReport(body?.message || "The reset preview could not be loaded. Nothing was deleted.");
      return;
    }
    setPreview(body.preview);
    setOpen(true);
  }

  async function confirm() {
    setPending(true);
    const response = await deskFetch("/api/videos/reset", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ confirmation: phrase }),
    });
    const body = (await response.json().catch(() => null)) as { message?: string } | null;
    setPending(false);
    setReport(body?.message || "The reset did not finish. Check the library before starting another run.");
    if (response.ok) {
      setOpen(false);
      setPhrase("");
      router.refresh();
    }
  }

  return (
    <div className="space-y-3">
      <Button type="button" variant="secondary" className="border-bad text-bad" onClick={() => void openDialog()}>
        RESET ALL VIDEOS
      </Button>
      {report ? <p className="text-sm leading-6">{report}</p> : null}
      {open && preview ? (
        <div className="fixed inset-0 z-20 flex items-end justify-center bg-black/40 p-4 sm:items-center" role="presentation">
          <div className="w-full max-w-lg space-y-4 rounded-2xl bg-white p-5 shadow-xl" role="dialog" aria-modal="true" aria-labelledby="reset-title">
            <div>
              <h2 id="reset-title" className="text-lg font-semibold">
                Reset all generated videos?
              </h2>
              <p className="mt-2 text-sm leading-6 text-muted">This cannot easily be undone. YouTube videos that are already published stay on YouTube.</p>
            </div>
            <ul className="space-y-1 text-sm leading-6">
              <li>{preview.videos} video records</li>
              <li>{preview.jobs} jobs, including {preview.queued} queued and {preview.failed} failed</li>
              <li>{preview.files} generated files, captions, and thumbnails recorded by this desk</li>
              <li>{preview.youtubeRecords} records that point at YouTube, removed here only</li>
            </ul>
            <p className="text-sm leading-6">The YouTube connection, Everyday Why channel, Daily Video Target, and worker stay in place.</p>
            <label className="block text-sm">
              Type RESET VIDEOS to confirm
              <Input className="mt-1" value={phrase} onChange={(event) => setPhrase(event.target.value)} autoComplete="off" />
            </label>
            <div className="flex flex-wrap justify-end gap-2">
              <Button type="button" variant="ghost" onClick={() => setOpen(false)} disabled={pending}>
                Cancel
              </Button>
              <Button type="button" className="bg-bad" disabled={pending || phrase !== "RESET VIDEOS"} onClick={() => void confirm()}>
                {pending ? "Clearing…" : "Clear generated videos"}
              </Button>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}
