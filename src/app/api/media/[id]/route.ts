import { readFile } from "fs/promises";
import { resolve } from "path";
import { NextResponse } from "next/server";
import { getStore, mediaDir } from "@/lib/shorts/runtime";

export async function GET(request: Request, context: { params: Promise<{ id: string }> }) {
  const { id } = await context.params;
  const video = getStore().getVideo(id);
  if (!video) return new NextResponse("Not found", { status: 404 });
  const kind = new URL(request.url).searchParams.get("kind");
  const source = kind === "thumb" ? video.thumbnailPath : kind === "captions" ? video.captionsPath : video.filePath;
  if (!source) return new NextResponse("Not found", { status: 404 });
  const root = resolve(mediaDir());
  const target = resolve(source);
  if (!target.startsWith(root)) return new NextResponse("Not found", { status: 404 });
  const bytes = await readFile(target);
  const type = kind === "thumb" ? "image/jpeg" : kind === "captions" ? "text/plain; charset=utf-8" : "video/mp4";
  return new NextResponse(new Uint8Array(bytes), { headers: { "Content-Type": type, "Cache-Control": "no-store" } });
}
