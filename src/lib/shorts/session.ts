import { createHmac, timingSafeEqual } from "crypto";

export const SESSION_COOKIE = "shorts_session";
const TWELVE_HOURS = 12 * 60 * 60 * 1000;

export function dashboardMode() {
  return process.env.SHORTS_RUNTIME === "dashboard";
}

export function signSession(secret: string, now = Date.now()) {
  const payload = Buffer.from(JSON.stringify({ exp: now + TWELVE_HOURS })).toString("base64url");
  const sig = createHmac("sha256", secret).update(payload).digest("base64url");
  return `${payload}.${sig}`;
}

export function verifySession(token: string, secret: string, now = Date.now()) {
  const [payload, sig] = token.split(".");
  if (!payload || !sig || token.split(".").length !== 2) return false;
  const expected = createHmac("sha256", secret).update(payload).digest("base64url");
  if (!sameText(sig, expected)) return false;
  try {
    const body = JSON.parse(Buffer.from(payload, "base64url").toString("utf8")) as { exp?: unknown };
    return typeof body.exp === "number" && body.exp > now;
  } catch {
    return false;
  }
}

export function sameText(left: string, right: string) {
  const a = Buffer.from(left);
  const b = Buffer.from(right);
  if (a.length !== b.length) return false;
  return timingSafeEqual(a, b);
}

export function readCookie(header: string | null, name: string) {
  if (!header) return "";
  for (const part of header.split(";")) {
    const [key, ...rest] = part.trim().split("=");
    if (key === name) return decodeURIComponent(rest.join("="));
  }
  return "";
}

export function sessionCookie(token: string, secure: boolean) {
  const flags = ["HttpOnly", "SameSite=Lax", "Path=/", `Max-Age=${TWELVE_HOURS / 1000}`];
  if (secure) flags.push("Secure");
  return `${SESSION_COOKIE}=${encodeURIComponent(token)}; ${flags.join("; ")}`;
}

export function clearSessionCookie(secure: boolean) {
  const flags = ["HttpOnly", "SameSite=Lax", "Path=/", "Max-Age=0"];
  if (secure) flags.push("Secure");
  return `${SESSION_COOKIE}=; ${flags.join("; ")}`;
}
