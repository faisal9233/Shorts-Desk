import { NextResponse } from "next/server";
import { z } from "zod";
import { getStore } from "@/lib/shorts/runtime";

const bodySchema = z.object({
  name: z.string().min(1),
  niche: z.string().min(1),
  dailyTarget: z.number().optional(),
});

export async function POST(request: Request) {
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return NextResponse.json({ ok: false, message: "Name and niche are required." }, { status: 400 });
  const result = getStore().createChannel(parsed.data);
  return NextResponse.json(
    { ok: result.ok, message: result.ok ? `${result.channel.name} was added as ${result.channel.activation}.` : result.reason },
    { status: result.ok ? 200 : 422 },
  );
}
