import { NextResponse } from "next/server";
import { guardNavigation } from "@/lib/shorts/access";
import { newOauthState, oauthSetup, youtubeAuthUrl } from "@/lib/shorts/oauth";
import { deskOriginFromRequest, oauthCallbackUri } from "@/lib/shorts/public-origin";

export async function GET(request: Request) {
  const access = await guardNavigation(request);
  if (access instanceof Response) return access;
  const url = new URL(request.url);
  const channelId = url.searchParams.get("channelId") || "";
  const store = access.store;
  const channel = store.getChannel(channelId);
  const origin = deskOriginFromRequest(request);
  if (!origin) return NextResponse.json({ ok: false, message: "The public dashboard address is not available." }, { status: 500 });
  if (!channel) return NextResponse.redirect(new URL("/channels?oauth=error", origin));
  const redirectUri = oauthCallbackUri(origin, process.env.YOUTUBE_REDIRECT_URI);
  const setup = oauthSetup({
    clientId: process.env.GOOGLE_CLIENT_ID,
    clientSecret: process.env.GOOGLE_CLIENT_SECRET,
    redirectUri,
  });
  if (!setup.ready || !process.env.GOOGLE_CLIENT_ID) {
    store.setConnection(channel.id, "needs_setup");
    return NextResponse.redirect(new URL("/channels?oauth=missing", origin));
  }
  const state = newOauthState();
  store.saveOauthState(state, channel.id);
  return NextResponse.redirect(
    youtubeAuthUrl({
      clientId: process.env.GOOGLE_CLIENT_ID,
      redirectUri,
      state,
    }),
  );
}
