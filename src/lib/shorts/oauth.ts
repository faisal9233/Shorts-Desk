import { createHash, randomBytes } from "crypto";

const SCOPES = [
  "https://www.googleapis.com/auth/youtube.upload",
  // Playlists, the Short's links and the chapters in the description (the Marketing Agent).
  "https://www.googleapis.com/auth/youtube",
  "https://www.googleapis.com/auth/youtube.readonly",
  "https://www.googleapis.com/auth/yt-analytics.readonly",
];

export function youtubeAuthUrl(input: { clientId: string; redirectUri: string; state: string }) {
  const url = new URL("https://accounts.google.com/o/oauth2/v2/auth");
  url.searchParams.set("client_id", input.clientId);
  url.searchParams.set("redirect_uri", input.redirectUri);
  url.searchParams.set("response_type", "code");
  url.searchParams.set("scope", SCOPES.join(" "));
  url.searchParams.set("access_type", "offline");
  url.searchParams.set("include_granted_scopes", "true");
  url.searchParams.set("prompt", "select_account consent");
  url.searchParams.set("state", input.state);
  return url.toString();
}

export function oauthSetup(env: { clientId?: string; clientSecret?: string; redirectUri?: string }) {
  const missing = [
    ["GOOGLE_OAUTH_CLIENT_ID", env.clientId],
    ["GOOGLE_OAUTH_CLIENT_SECRET", env.clientSecret],
    ["YOUTUBE_REDIRECT_URI", env.redirectUri],
  ].filter((entry) => !entry[1]).map((entry) => entry[0] as string);
  return {
    ready: missing.length === 0,
    missing,
    passwordRequested: false,
  };
}

export function newOauthState() {
  return randomBytes(24).toString("hex");
}

export function stateKey(channelId: string, state: string) {
  return createHash("sha256").update(`${channelId}:${state}`).digest("hex");
}
