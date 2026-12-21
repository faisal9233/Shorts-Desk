import { afterEach, describe, expect, it } from "vitest";
import { googleClientId, googleClientSecret, metaAppId, metaAppSecret } from "@/lib/app-keys";

const NAMES = ["GOOGLE_OAUTH_CLIENT_ID", "GOOGLE_CLIENT_ID", "GOOGLE_OAUTH_CLIENT_SECRET", "GOOGLE_CLIENT_SECRET", "META_APP_ID", "FACEBOOK_APP_ID", "META_APP_SECRET", "FACEBOOK_APP_SECRET"];
const saved = Object.fromEntries(NAMES.map((name) => [name, process.env[name]]));

afterEach(() => {
  for (const name of NAMES) {
    if (saved[name] === undefined) delete process.env[name];
    else process.env[name] = saved[name];
  }
});

describe("app keys on Render", () => {
  it("reads the new names first and still accepts the old ones", () => {
    for (const name of NAMES) delete process.env[name];
    process.env.GOOGLE_CLIENT_ID = "old-id";
    process.env.FACEBOOK_APP_SECRET = "old-secret";
    expect(googleClientId()).toBe("old-id");
    expect(metaAppSecret()).toBe("old-secret");
    process.env.GOOGLE_OAUTH_CLIENT_ID = "new-id";
    process.env.GOOGLE_OAUTH_CLIENT_SECRET = "new-secret";
    process.env.META_APP_ID = "meta-id";
    process.env.META_APP_SECRET = "  ";
    expect(googleClientId()).toBe("new-id");
    expect(googleClientSecret()).toBe("new-secret");
    expect(metaAppId()).toBe("meta-id");
    expect(metaAppSecret()).toBe("old-secret");
  });
});
