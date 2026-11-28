import { NextResponse } from "next/server";
import { z } from "zod";
import { clearSessionCookie, sameText, sessionCookie, signSession } from "@/lib/shorts/session";

const bodySchema = z.object({ token: z.string().min(1).max(500) });

function secureCookie() {
  return process.env.RENDER === "true" || process.env.NODE_ENV === "production";
}

export async function POST(request: Request) {
  const expected = process.env.DASHBOARD_TOKEN || "";
  const secret = process.env.TOKEN_SECRET || "";
  if (expected.length < 16 || secret.length < 16) {
    return NextResponse.json({ ok: false, message: "Dashboard sign-in is not configured on this host." }, { status: 503 });
  }
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success || !sameText(parsed.data.token, expected)) {
    return NextResponse.json({ ok: false, message: "That desk token was not accepted." }, { status: 401 });
  }
  const response = NextResponse.json({ ok: true, message: "Signed in." });
  response.headers.set("set-cookie", sessionCookie(signSession(secret), secureCookie()));
  return response;
}

export async function DELETE() {
  const response = NextResponse.json({ ok: true, message: "Signed out." });
  response.headers.set("set-cookie", clearSessionCookie(secureCookie()));
  return response;
}
