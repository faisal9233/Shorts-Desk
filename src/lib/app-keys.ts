/**
 * The Google and Meta app keys, read from Render's environment.
 * The new names (GOOGLE_OAUTH_CLIENT_ID, GOOGLE_OAUTH_CLIENT_SECRET, META_APP_ID, META_APP_SECRET) come first;
 * the old names still work, so nothing disconnects while Render is being changed.
 */
const pick = (...names: string[]) => {
  for (const name of names) {
    const value = process.env[name]?.trim();
    if (value) return value;
  }
  return undefined;
};

export const googleClientId = () => pick("GOOGLE_OAUTH_CLIENT_ID", "GOOGLE_CLIENT_ID");
export const googleClientSecret = () => pick("GOOGLE_OAUTH_CLIENT_SECRET", "GOOGLE_CLIENT_SECRET");
export const metaAppId = () => pick("META_APP_ID", "FACEBOOK_APP_ID");
export const metaAppSecret = () => pick("META_APP_SECRET", "FACEBOOK_APP_SECRET");
