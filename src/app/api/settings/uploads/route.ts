import { NextResponse } from "next/server";
import { z } from "zod";
import { getStore } from "@/lib/shorts/runtime";

const bodySchema = z.object({ confirm: z.string() });

export async function POST(request: Request) {
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return NextResponse.json({ ok: false, message: "Confirmation text is required." }, { status: 400 });
  const store = getStore();
  if (parsed.data.confirm === "ARM UPLOADS") {
    store.setSetting("upload_armed", "true");
    return NextResponse.json({ ok: true, message: "Uploads are armed. A video still needs OAuth, a passing check, and quota." });
  }
  if (parsed.data.confirm === "LOCK UPLOADS") {
    store.setSetting("upload_armed", "false");
    return NextResponse.json({ ok: true, message: "Uploads are locked again." });
  }
  return NextResponse.json({ ok: false, message: "Type ARM UPLOADS or LOCK UPLOADS exactly." }, { status: 422 });
}
