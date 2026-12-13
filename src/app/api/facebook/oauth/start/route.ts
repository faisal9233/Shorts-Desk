import { NextResponse } from "next/server";
import { guardNavigation } from "@/lib/shorts/access";
import { newOauthState } from "@/lib/shorts/oauth";
import { deskOriginFromRequest } from "@/lib/shorts/public-origin";
import { facebookAuthUrl, facebookCallbackUri, facebookSetup } from "@/lib/studio/facebook";

export async function GET(request: Request) {
  const access = await guardNavigation(request);
  if (access instanceof Response) return access;
  const origin = deskOriginFromRequest(request);
  if (!origin) return NextResponse.json({ ok: false, message: "The public dashboard address is not available." }, { status: 500 });
  const appId = process.env.FACEBOOK_APP_ID;
  const setup = facebookSetup({ appId, appSecret: process.env.FACEBOOK_APP_SECRET });
  if (!setup.ready || !appId) return NextResponse.redirect(new URL("/social?facebook=missing", origin));
  const state = newOauthState();
  access.store.saveOauthState(state, "facebook");
  return NextResponse.redirect(facebookAuthUrl({ appId, redirectUri: facebookCallbackUri(origin), state }));
}
