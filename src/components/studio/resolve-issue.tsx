"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { deskFetch } from "@/lib/desk-fetch";

export function ResolveIssue({ id }: { id: number }) {
  const router = useRouter();
  const [pending, setPending] = useState(false);
  async function resolve() {
    setPending(true);
    await deskFetch(`/api/studio/issues/${id}`, { method: "POST" });
    setPending(false);
    router.refresh();
  }
  return (
    <Button variant="secondary" size="sm" onClick={resolve} disabled={pending}>
      {pending ? "Saving…" : "Mark fixed"}
    </Button>
  );
}
