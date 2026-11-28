import { NextResponse } from "next/server";
import { recheckShort } from "@/lib/shorts/recheck";
import { getStore } from "@/lib/shorts/runtime";

export async function POST(_request: Request, context: { params: Promise<{ id: string }> }) {
  const { id } = await context.params;
  const result = await recheckShort(getStore(), id);
  return NextResponse.json(result, { status: result.ok ? 200 : 422 });
}
