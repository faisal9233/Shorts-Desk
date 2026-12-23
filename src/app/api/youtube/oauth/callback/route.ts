import { NextResponse } from "next/server";
import { guardRead } from "@/lib/shorts/access";
import { deskOriginFromRequest, oauthCallbackUri } from "@/lib/shorts/public-origin";
import { fetchMineChannel } from "@/lib/shorts/youtube";
import { googleClientId, googleClientSecret } from "@/lib/app-keys";
import { WHY_CHANNEL_NAME, checkConnectedChannel } from "@/lib/why/channel";

export async function GET(request: Request) {
  const url = new URL(request.url);
  const origin = deskOriginFromRequest(request);
  if (!origin) return NextResponse.json({ ok: false, message: "The public dashboard address is not available." }, { status: 500 });
  const access = await guardRead(request);
  if (access instanceof Response) return NextResponse.redirect(new URL("/channels?oauth=error", origin));
  const code = url.searchParams.get("code");
  const state = url.searchParams.get("state");
  const store = access.store;
  const channelId = state ? store.takeOauthState(state) : null;
  const redirectUri = oauthCallbackUri(origin, process.env.YOUTUBE_REDIRECT_URI);
  const clientId = googleClientId();
  const clientSecret = googleClientSecret();
  if (!code || !channelId || !clientId || !clientSecret) {
    return NextResponse.redirect(new URL("/channels?oauth=error", origin));
  }
  const tokenResponse = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      code,
      client_id: clientId,
      client_secret: clientSecret,
      redirect_uri: redirectUri,
      grant_type: "authorization_code",
    }),
  });
  const token = (await tokenResponse.json().catch(() => null)) as { access_token?: string; refresh_token?: string; expires_in?: number; scope?: string } | null;
  if (!tokenResponse.ok || !token?.access_token) {
    return NextResponse.redirect(new URL("/channels?oauth=error", origin));
  }
  const expiry = token.expires_in ? new Date(Date.now() + token.expires_in * 1000).toISOString() : undefined;
  store.saveToken(channelId, {
    accessToken: token.access_token,
    refreshToken: token.refresh_token,
    expiry,
    scope: token.scope || "youtube",
  });
  const mine = await fetchMineChannel(token.access_token).catch(() => null);
  const isWhy = store.getChannel(channelId)?.name === WHY_CHANNEL_NAME;
  const checked = checkConnectedChannel(store, channelId, mine);
  if (!checked.ok) {
    // The wrong channel was picked: forget this connection at once, so nothing can be uploaded to it.
    store.dropToken(channelId);
    store.setSetting("youtube_connect_note", JSON.stringify({ at: new Date().toISOString(), ok: false, message: checked.message }));
    return NextResponse.redirect(new URL(`/social?youtube=wrong${isWhy ? "&studio=why" : ""}`, origin));
  }
  store.setConnection(channelId, "connected", mine);
  store.setSetting("youtube_connect_note", JSON.stringify({ at: new Date().toISOString(), ok: true, message: checked.message }));
  return NextResponse.redirect(new URL(isWhy ? "/social?youtube=connected&studio=why" : "/channels?oauth=connected", origin));
}
