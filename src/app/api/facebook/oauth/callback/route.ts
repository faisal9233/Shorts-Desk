import { NextResponse } from "next/server";
import { guardRead } from "@/lib/shorts/access";
import { deskOriginFromRequest } from "@/lib/shorts/public-origin";
import { exchangeFacebookCode, facebookCallbackUri, saveFacebookPages } from "@/lib/studio/facebook";

export async function GET(request: Request) {
  const url = new URL(request.url);
  const origin = deskOriginFromRequest(request);
  if (!origin) return NextResponse.json({ ok: false, message: "The public dashboard address is not available." }, { status: 500 });
  const access = await guardRead(request);
  if (access instanceof Response) return NextResponse.redirect(new URL("/social?facebook=error", origin));
  const state = url.searchParams.get("state");
  const code = url.searchParams.get("code");
  const owner = state ? access.store.takeOauthState(state) : null;
  const appId = process.env.FACEBOOK_APP_ID;
  const appSecret = process.env.FACEBOOK_APP_SECRET;
  if (url.searchParams.get("error")) return NextResponse.redirect(new URL("/social?facebook=cancelled", origin));
  if (!code || owner !== "facebook" || !appId || !appSecret) return NextResponse.redirect(new URL("/social?facebook=error", origin));
  const result = await exchangeFacebookCode({ code, appId, appSecret, redirectUri: facebookCallbackUri(origin) });
  if (!result.ok) return NextResponse.redirect(new URL(`/social?facebook=${result.message.startsWith("No Facebook Page") ? "nopage" : "error"}`, origin));
  saveFacebookPages(access.store, result.pages);
  return NextResponse.redirect(new URL("/social?facebook=connected", origin));
}
