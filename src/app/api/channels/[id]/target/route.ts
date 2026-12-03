import { z } from "zod";
import { deskJson, guardAction } from "@/lib/shorts/access";
import { MAX_DAILY_TARGET } from "@/lib/shorts/types";

const bodySchema = z.object({
  dailyTarget: z.number().int().min(1).max(MAX_DAILY_TARGET),
});

export async function POST(request: Request, context: { params: Promise<{ id: string }> }) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const { id } = await context.params;
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) {
    return deskJson(
      { ok: false, message: `Daily Video Target must be a whole number from 1 to ${MAX_DAILY_TARGET}. The current target was not reduced.` },
      400,
    );
  }
  const before = access.store.getChannel(id);
  if (!before) return deskJson({ ok: false, message: "Channel not found." }, 404);
  const result = access.store.setDailyTarget(id, parsed.data.dailyTarget);
  if (!result.ok || !result.channel) return deskJson({ ok: false, message: result.ok ? "Channel not found." : result.reason }, 422);
  return deskJson({
    ok: true,
    message: `Daily Video Target is now ${result.dailyTarget} videos for this Singapore day. This changes generation only. The YouTube channel and upload quota were not changed.`,
    dailyTarget: result.dailyTarget,
  });
}
