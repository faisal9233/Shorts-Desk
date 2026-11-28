import { NextResponse } from "next/server";
import { advancePublishing } from "@/lib/shorts/pipeline";
import { getStore } from "@/lib/shorts/runtime";
import { uploadYoutubeShort } from "@/lib/shorts/youtube";

export async function POST(_request: Request, context: { params: Promise<{ id: string }> }) {
  const { id } = await context.params;
  const result = await advancePublishing(getStore(), id, uploadYoutubeShort);
  return NextResponse.json(result, { status: result.ok ? 200 : 422 });
}
