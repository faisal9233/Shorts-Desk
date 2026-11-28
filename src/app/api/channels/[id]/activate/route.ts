import { NextResponse } from "next/server";
import { z } from "zod";
import { getStore } from "@/lib/shorts/runtime";

const bodySchema = z.object({ replacePilot: z.boolean().optional() });

export async function POST(request: Request, context: { params: Promise<{ id: string }> }) {
  const { id } = await context.params;
  const parsed = bodySchema.safeParse(await request.json().catch(() => ({})));
  const result = getStore().activateChannel(id, Boolean(parsed.success && parsed.data.replacePilot));
  return NextResponse.json(
    { ok: result.ok, message: result.ok ? "Pilot switched. The previous pilot is now standby." : result.reason },
    { status: result.ok ? 200 : 422 },
  );
}
