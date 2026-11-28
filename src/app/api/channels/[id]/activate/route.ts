import { z } from "zod";
import { deskJson, guardAction } from "@/lib/shorts/access";

const bodySchema = z.object({ replacePilot: z.boolean().optional() });

export async function POST(request: Request, context: { params: Promise<{ id: string }> }) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const { id } = await context.params;
  const parsed = bodySchema.safeParse(await request.json().catch(() => ({})));
  const result = access.store.activateChannel(id, Boolean(parsed.success && parsed.data.replacePilot));
  return deskJson(
    { ok: result.ok, message: result.ok ? "Pilot switched. The previous pilot is now standby." : result.reason },
    result.ok ? 200 : 422,
  );
}
