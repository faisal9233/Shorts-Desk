import { z } from "zod";
import { deskJson, guardAction } from "@/lib/shorts/access";
import { MAX_DAILY_TARGET } from "@/lib/shorts/types";

const bodySchema = z.object({
  name: z.string().min(1).max(80),
  niche: z.string().min(1).max(80),
  dailyTarget: z.number().int().min(1).max(MAX_DAILY_TARGET).optional(),
});

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "Name and niche are required." }, 400);
  const result = access.store.createChannel(parsed.data);
  return deskJson(
    { ok: result.ok, message: result.ok ? `${result.channel.name} was added as ${result.channel.activation}.` : result.reason },
    result.ok ? 200 : 422,
  );
}
