import { z } from "zod";
import { deskJson, guardAction } from "@/lib/shorts/access";

const bodySchema = z.object({
  channelId: z.string().min(1).max(80),
  topic: z.string().min(12).max(180),
  sourceNotes: z.string().min(40).max(4000),
});

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) {
    return deskJson({ ok: false, message: "Queue a specific topic and a note of at least 40 characters." }, 400);
  }
  const channel = access.store.getChannel(parsed.data.channelId);
  if (!channel || channel.activation !== "pilot") {
    return deskJson({ ok: false, message: "Only the pilot channel accepts a queued topic." }, 422);
  }
  access.store.addTopic(parsed.data);
  return deskJson({ ok: true, message: "Queued. The scheduler will not run until you start it." });
}
