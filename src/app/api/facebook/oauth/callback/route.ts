import { NextResponse } from "next/server";
import { guardRead } from "@/lib/shorts/access";
import { deskOriginFromRequest } from "@/lib/shorts/public-origin";
import { getStore } from "@/lib/shorts/runtime";
import { addIssue } from "@/lib/studio/engine";
import { exchangeFacebookCode, facebookCallbackUri, recordFacebookAttempt, saveFacebookPages } from "@/lib/studio/facebook";
import { withStudio } from "@/lib/studio/service";
import { metaAppId, metaAppSecret } from "@/lib/app-keys";

export async function GET(request: Request) {
  const url = new URL(request.url);
  const origin = deskOriginFromRequest(request);
  if (!origin) return NextResponse.json({ ok: false, message: "The public dashboard address is not available." }, { status: 500 });
  const fail = (code: string, message: string) => {
    recordFacebookAttempt(getStore(), false, message);
    try {
      withStudio((db) => addIssue(db, { area: "social", agent: "facebook", title: "Facebook connect did not finish", detail: message }));
    } catch {
      // The Issues tab is a convenience; the Social tab still shows the message.
    }
    return NextResponse.redirect(new URL(`/social?facebook=${code}`, origin));
  };
  const access = await guardRead(request);
  if (access instanceof Response) return fail("error", "When Facebook came back, this browser was not signed in to the desk. Sign in to the desk in the same browser, then click Connect Facebook again.");
  const facebookError = url.searchParams.get("error_description") || url.searchParams.get("error_reason") || url.searchParams.get("error");
  if (facebookError) return fail("cancelled", `Facebook stopped the connection: ${facebookError.slice(0, 300)}`);
  const state = url.searchParams.get("state");
  const code = url.searchParams.get("code");
  const owner = state ? access.store.takeOauthState(state) : null;
  const appId = metaAppId();
  const appSecret = metaAppSecret();
  if (!appId || !appSecret) return fail("missing", "META_APP_ID or META_APP_SECRET is missing on Render.");
  if (!code) return fail("error", "Facebook came back without a code. Click Connect Facebook again.");
  if (owner !== "facebook") return fail("error", "The connect link had expired, usually because Render restarted in between. Click Connect Facebook again and finish within a few minutes.");
  const result = await exchangeFacebookCode({ code, appId, appSecret, redirectUri: facebookCallbackUri(origin) });
  if (!result.ok) return fail(result.message.startsWith("No Facebook Page") ? "nopage" : "error", `Facebook said: ${result.message.slice(0, 400)}`);
  saveFacebookPages(access.store, result.pages);
  recordFacebookAttempt(access.store, true, `Connected ${result.pages.length} Page${result.pages.length === 1 ? "" : "s"}.`);
  try {
    withStudio((db) => db.prepare("UPDATE issues SET resolved_at = ? WHERE title = 'Facebook connect did not finish' AND resolved_at IS NULL").run(new Date().toISOString()));
  } catch {
    // Nothing else depends on it.
  }
  return NextResponse.redirect(new URL("/social?facebook=connected", origin));
}
