import { NextResponse } from "next/server";
import { guardNavigation } from "@/lib/shorts/access";
import { deskOriginFromRequest } from "@/lib/shorts/public-origin";
import { ensureWhyChannel } from "@/lib/why/channel";

/** Starts the Google connection for the Dunya Ki Sair channel (its own record, never the kids channel). */
export async function GET(request: Request) {
  const access = await guardNavigation(request);
  if (access instanceof Response) return access;
  const origin = deskOriginFromRequest(request);
  if (!origin) return NextResponse.json({ ok: false, message: "The public dashboard address is not available." }, { status: 500 });
  const channel = ensureWhyChannel(access.store);
  return NextResponse.redirect(new URL(`/api/youtube/oauth/start?channelId=${encodeURIComponent(channel.id)}`, origin));
}
