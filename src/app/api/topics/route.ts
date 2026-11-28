import { NextResponse } from "next/server";
import { z } from "zod";
import { getStore } from "@/lib/shorts/runtime";

const bodySchema = z.object({
  channelId: z.string().min(1),
  topic: z.string().min(12),
  sourceNotes: z.string().min(40),
});

export async function POST(request: Request) {
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) {
    return NextResponse.json({ ok: false, message: "Queue a specific topic and a note of at least 40 characters." }, { status: 400 });
  }
  const store = getStore();
  const channel = store.getChannel(parsed.data.channelId);
  if (!channel || channel.activation !== "pilot") {
    return NextResponse.json({ ok: false, message: "Only the pilot channel accepts a queued topic." }, { status: 422 });
  }
  store.addTopic(parsed.data);
  return NextResponse.json({ ok: true, message: "Queued. The scheduler will not run until you start it." });
}
