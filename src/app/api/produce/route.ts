import { NextResponse } from "next/server";
import { z } from "zod";
import { pythonEngine } from "@/lib/shorts/engine";
import { produceShort } from "@/lib/shorts/pipeline";
import { mediaDir, getStore } from "@/lib/shorts/runtime";
import { ANGLES, type Angle } from "@/lib/shorts/types";

const bodySchema = z.object({
  channelId: z.string().min(1),
  topic: z.string().min(1),
  sourceNotes: z.string().min(1),
  angle: z.string().optional(),
});

export async function POST(request: Request) {
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return NextResponse.json({ ok: false, message: "Topic, note, and channel are required." }, { status: 400 });
  const angle = ANGLES.find((item) => item === parsed.data.angle) as Angle | undefined;
  const result = await produceShort(
    getStore(),
    { ...parsed.data, angle, outDir: mediaDir() },
    pythonEngine(),
  );
  return NextResponse.json(result, { status: result.ok ? 200 : 422 });
}
