import { NextResponse } from "next/server";
import { getStore } from "@/lib/shorts/runtime";

export async function GET(request: Request) {
  const url = new URL(request.url);
  const origin = `${url.protocol}//${url.host}`;
  const code = url.searchParams.get("code");
  const state = url.searchParams.get("state");
  const store = getStore();
  const channelId = state ? store.takeOauthState(state) : null;
  if (!code || !channelId || !process.env.GOOGLE_CLIENT_ID || !process.env.GOOGLE_CLIENT_SECRET || !process.env.YOUTUBE_REDIRECT_URI) {
    return NextResponse.redirect(new URL("/channels?oauth=error", origin));
  }
  const tokenResponse = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      code,
      client_id: process.env.GOOGLE_CLIENT_ID,
      client_secret: process.env.GOOGLE_CLIENT_SECRET,
      redirect_uri: process.env.YOUTUBE_REDIRECT_URI,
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
  return NextResponse.redirect(new URL("/channels?oauth=connected", origin));
}
