import { z } from "zod";
import { deskJson, guardAction } from "@/lib/shorts/access";
import { productionRequest } from "@/lib/shorts/production";

const bodySchema = z.object({
  channelId: z.string().min(1).max(80),
  topic: z.string().min(1).max(180),
  sourceNotes: z.string().max(4000).optional(),
  angle: z.string().max(40).optional(),
});

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "Enter a topic for the Short." }, 400);
  const prepared = productionRequest(parsed.data);
  if (!prepared.ok) return deskJson(prepared, 400);
  const channel = access.store.getChannel(parsed.data.channelId);
  if (!channel || channel.activation !== "pilot") {
    return deskJson({ ok: false, message: "Only the pilot channel accepts a queued topic." }, 422);
  }
  access.store.addTopic({ channelId: channel.id, topic: prepared.topic, sourceNotes: prepared.sourceNotes, angle: prepared.angle });
  return deskJson({ ok: true, message: "Queued. The scheduler will not run until you start it." });
}
