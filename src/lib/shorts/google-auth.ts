export async function refreshGoogleAccess(input: {
  accessToken: string;
  refreshToken: string;
  expiry: string | null;
  clientId: string;
  clientSecret: string;
  now?: Date;
  fetchImpl?: typeof fetch;
}) {
  const now = input.now || new Date();
  const expiry = input.expiry ? new Date(input.expiry).getTime() : 0;
  if (input.accessToken && expiry - now.getTime() > 60_000) {
    return { ok: true as const, accessToken: input.accessToken, refreshToken: input.refreshToken, expiry: input.expiry, refreshed: false };
  }
  if (!input.refreshToken) {
    return { ok: false as const, revoked: false, message: "YouTube needs to be connected once. Nothing was uploaded." };
  }
  if (!input.clientId || !input.clientSecret) {
    return { ok: false as const, revoked: false, message: "The YouTube connection is missing its client setup. Nothing was uploaded." };
  }
  const fetchImpl = input.fetchImpl || fetch;
  let response: Response;
  try {
    response = await fetchImpl("https://oauth2.googleapis.com/token", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({
        client_id: input.clientId,
        client_secret: input.clientSecret,
        refresh_token: input.refreshToken,
        grant_type: "refresh_token",
      }),
    });
  } catch {
    return { ok: false as const, revoked: false, message: "YouTube could not be reached. Nothing was uploaded." };
  }
  const body = (await response.json().catch(() => null)) as { access_token?: string; refresh_token?: string; expires_in?: number; error?: string } | null;
  if (!response.ok || !body?.access_token) {
    const revoked = body?.error === "invalid_grant";
    return {
      ok: false as const,
      revoked,
      message: revoked ? "YouTube authorization was revoked. Connect the channel once again. Nothing was uploaded." : "YouTube did not refresh the connection. Nothing was uploaded.",
    };
  }
  const nextExpiry = body.expires_in ? new Date(now.getTime() + body.expires_in * 1000).toISOString() : input.expiry;
  return {
    ok: true as const,
    accessToken: body.access_token,
    refreshToken: body.refresh_token || input.refreshToken,
    expiry: nextExpiry,
    refreshed: true,
  };
}
