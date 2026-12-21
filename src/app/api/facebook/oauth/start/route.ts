import { NextResponse } from "next/server";
import { guardNavigation } from "@/lib/shorts/access";
import { newOauthState } from "@/lib/shorts/oauth";
import { deskOriginFromRequest } from "@/lib/shorts/public-origin";
import { facebookAuthUrl, facebookCallbackUri, facebookSetup } from "@/lib/studio/facebook";
import { metaAppId, metaAppSecret } from "@/lib/app-keys";

export async function GET(request: Request) {
  const access = await guardNavigation(request);
  if (access instanceof Response) return access;
  const origin = deskOriginFromRequest(request);
  if (!origin) return NextResponse.json({ ok: false, message: "The public dashboard address is not available." }, { status: 500 });
  const appId = metaAppId();
  const setup = facebookSetup({ appId, appSecret: metaAppSecret() });
  if (!setup.ready || !appId) return NextResponse.redirect(new URL("/social?facebook=missing", origin));
  const state = newOauthState();
  access.store.saveOauthState(state, "facebook");
  return NextResponse.redirect(facebookAuthUrl({ appId, redirectUri: facebookCallbackUri(origin), state }));
}
