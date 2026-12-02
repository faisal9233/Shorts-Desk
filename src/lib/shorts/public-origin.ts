export const OAUTH_CALLBACK_PATH = "/api/youtube/oauth/callback";

export function publicDeskOrigin(input: {
  requestUrl?: string | null;
  forwardedHost?: string | null;
  forwardedProto?: string | null;
  host?: string | null;
  renderExternalUrl?: string | null;
}) {
  const forwarded = originFrom(input.forwardedProto, input.forwardedHost);
  const fromHost = originFrom(input.forwardedProto || protocolOf(input.requestUrl), input.host);
  const candidates = [input.renderExternalUrl, forwarded, fromHost, input.requestUrl];
  for (const candidate of candidates) {
    const origin = acceptedOrigin(candidate);
    if (origin) return origin;
  }
  return null;
}

export function oauthCallbackUri(origin: string, configured?: string | null) {
  const canonical = new URL(OAUTH_CALLBACK_PATH, origin);
  canonical.search = "";
  canonical.hash = "";
  if (!configured) return canonical.toString();
  try {
    const given = new URL(configured);
    if (given.origin === canonical.origin && given.pathname === OAUTH_CALLBACK_PATH && !given.search && !given.hash && !given.username && !given.password) {
      return given.toString();
    }
  } catch {
    return canonical.toString();
  }
  return canonical.toString();
}

export function deskOriginFromRequest(request: Request, renderExternalUrl = process.env.RENDER_EXTERNAL_URL) {
  return publicDeskOrigin({
    requestUrl: request.url,
    forwardedHost: request.headers.get("x-forwarded-host"),
    forwardedProto: request.headers.get("x-forwarded-proto"),
    host: request.headers.get("host"),
    renderExternalUrl,
  });
}

function originFrom(proto: string | null | undefined, host: string | null | undefined) {
  const name = firstHeader(host);
  const scheme = firstHeader(proto);
  if (!name || !scheme) return null;
  return `${scheme}://${name}`;
}

function protocolOf(value: string | null | undefined) {
  if (!value) return null;
  try {
    return new URL(value).protocol.replace(":", "");
  } catch {
    return null;
  }
}

function firstHeader(value: string | null | undefined) {
  return value?.split(",")[0]?.trim() || "";
}

function acceptedOrigin(value: string | null | undefined) {
  if (!value) return null;
  let url: URL;
  try {
    url = new URL(value);
  } catch {
    return null;
  }
  if (url.username || url.password) return null;
  const name = url.hostname.toLowerCase();
  if (!name || name === "0.0.0.0" || name === "::") return null;
  const local = name === "localhost" || name === "127.0.0.1";
  if (url.protocol === "https:") return url.origin;
  if (local && url.protocol === "http:") return url.origin;
  return null;
}
