"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { deskFetch } from "@/lib/desk-fetch";

export function FacebookControls({ pages, pageId }: { pages: Array<{ id: string; name: string }>; pageId: string | null }) {
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [notice, setNotice] = useState("");

  async function post(path: string, body?: unknown) {
    setPending(true);
    const response = await deskFetch(path, { method: "POST", headers: { "content-type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
    const json = (await response.json().catch(() => null)) as { message?: string } | null;
    setPending(false);
    setNotice(json?.message || "");
    router.refresh();
  }

  return (
    <div className="space-y-3">
      {pages.length > 1 ? (
        <label className="block text-sm">
          <span className="text-muted">Post videos to</span>
          <select
            className="mt-1 block h-10 w-full rounded-xl border border-line bg-white px-3"
            value={pageId || ""}
            disabled={pending}
            onChange={(event) => post("/api/facebook/page", { pageId: event.target.value })}
          >
            {pages.map((page) => (
              <option key={page.id} value={page.id}>
                {page.name}
              </option>
            ))}
          </select>
        </label>
      ) : null}
      <div className="flex flex-wrap gap-2">
        <a href="/api/facebook/oauth/start" className="inline-flex rounded-full border border-line px-4 py-2 text-sm hover:bg-[#f6f4ef]">
          Connect again
        </a>
        <Button variant="ghost" size="sm" disabled={pending} onClick={() => post("/api/facebook/disconnect")}>
          Disconnect
        </Button>
      </div>
      {notice ? <p className="text-sm text-muted">{notice}</p> : null}
    </div>
  );
}
