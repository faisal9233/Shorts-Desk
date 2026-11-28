import { NextResponse } from "next/server";
import { newOauthState, oauthSetup, youtubeAuthUrl } from "@/lib/shorts/oauth";
import { getStore } from "@/lib/shorts/runtime";

export async function GET(request: Request) {
  const url = new URL(request.url);
  const channelId = url.searchParams.get("channelId") || "";
  const store = getStore();
  const channel = store.getChannel(channelId);
  const origin = `${url.protocol}//${url.host}`;
  if (!channel) return NextResponse.redirect(new URL("/channels?oauth=error", origin));
  const setup = oauthSetup({
    clientId: process.env.GOOGLE_CLIENT_ID,
    clientSecret: process.env.GOOGLE_CLIENT_SECRET,
    redirectUri: process.env.YOUTUBE_REDIRECT_URI,
  });
  if (!setup.ready || !process.env.GOOGLE_CLIENT_ID || !process.env.YOUTUBE_REDIRECT_URI) {
    store.setConnection(channel.id, "needs_setup");
    return NextResponse.redirect(new URL("/channels?oauth=missing", origin));
  }
  const state = newOauthState();
  store.saveOauthState(state, channel.id);
  return NextResponse.redirect(
    youtubeAuthUrl({
      clientId: process.env.GOOGLE_CLIENT_ID,
      redirectUri: process.env.YOUTUBE_REDIRECT_URI,
      state,
    }),
  );
}
