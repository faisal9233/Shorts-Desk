import { NextResponse } from "next/server";
import { guardNavigation } from "@/lib/shorts/access";
import { newOauthState, oauthSetup, youtubeAuthUrl } from "@/lib/shorts/oauth";
import { deskOriginFromRequest, oauthCallbackUri } from "@/lib/shorts/public-origin";
import { googleClientId, googleClientSecret } from "@/lib/app-keys";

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
  const clientId = googleClientId();
  const setup = oauthSetup({
    clientId,
    clientSecret: googleClientSecret(),
    redirectUri,
  });
  if (!setup.ready || !clientId) {
    store.setConnection(channel.id, "needs_setup");
    return NextResponse.redirect(new URL("/channels?oauth=missing", origin));
  }
  const state = newOauthState();
  store.saveOauthState(state, channel.id);
  return NextResponse.redirect(
    youtubeAuthUrl({
      clientId,
      redirectUri,
      state,
    }),
  );
}
