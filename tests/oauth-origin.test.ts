import { describe, expect, it } from "vitest";
import { youtubeAuthUrl } from "../src/lib/shorts/oauth";
import { oauthCallbackUri, publicDeskOrigin } from "../src/lib/shorts/public-origin";

const production = "https://shorts-desk-k1s9.onrender.com";
const callback = `${production}/api/youtube/oauth/callback`;

describe("public OAuth origin", () => {
  it("ignores the 0.0.0.0 bind address and uses the Render host", () => {
    const origin = publicDeskOrigin({
      requestUrl: "https://0.0.0.0:10000/api/youtube/oauth/start?channelId=pilot",
      host: "0.0.0.0:10000",
      forwardedProto: "https",
      renderExternalUrl: production,
    });
    expect(origin).toBe(production);
    expect(oauthCallbackUri(origin || "", "https://0.0.0.0:10000/api/youtube/oauth/callback")).toBe(callback);
  });

  it("keeps a configured callback only when it is the public callback", () => {
    expect(oauthCallbackUri(production, callback)).toBe(callback);
    expect(oauthCallbackUri(production, "http://127.0.0.1:4721/api/youtube/oauth/callback")).toBe(callback);
    expect(oauthCallbackUri(production, "https://shorts-desk-k1s9.onrender.com/channels")).toBe(callback);
  });

  it("keeps the local dev origin and puts the callback on the Google start URL", () => {
    const origin = publicDeskOrigin({ requestUrl: "http://127.0.0.1:4721/api/youtube/oauth/start" });
    expect(origin).toBe("http://127.0.0.1:4721");
    const start = new URL(youtubeAuthUrl({ clientId: "client", redirectUri: oauthCallbackUri(origin || "", null), state: "abc" }));
    expect(start.origin).toBe("https://accounts.google.com");
    expect(start.searchParams.get("redirect_uri")).toBe("http://127.0.0.1:4721/api/youtube/oauth/callback");
    expect(start.searchParams.get("redirect_uri")).not.toContain("0.0.0.0");
  });
});
