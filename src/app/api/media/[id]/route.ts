import { readFile } from "fs/promises";
import { resolve, sep } from "path";
import { NextResponse } from "next/server";
import { guardRead } from "@/lib/shorts/access";

function insideRoot(root: string, target: string) {
  const base = resolve(root);
  const file = resolve(target);
  return file === base || file.startsWith(base + sep);
}

export async function GET(request: Request, context: { params: Promise<{ id: string }> }) {
  const access = await guardRead(request);
  if (access instanceof Response) return access;
  const { id } = await context.params;
  const video = access.store.getVideo(id);
  if (!video) return new NextResponse("Not found", { status: 404 });
  const kind = new URL(request.url).searchParams.get("kind");
  const source = kind === "thumb" ? video.thumbnailPath : kind === "captions" ? video.captionsPath : video.filePath;
  if (!source || !insideRoot(access.media, source)) return new NextResponse("Not found", { status: 404 });
  const bytes = await readFile(source);
  const type = kind === "thumb" ? "image/jpeg" : kind === "captions" ? "text/plain; charset=utf-8" : "video/mp4";
  return new NextResponse(new Uint8Array(bytes), {
    headers: { "Content-Type": type, "Cache-Control": "private, no-store" },
  });
}
