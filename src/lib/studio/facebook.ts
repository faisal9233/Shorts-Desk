import { whyFacebookPageId } from "@/lib/why/channel";
import type { ShortsStore } from "../shorts/db";

/** Facebook Page connection for the kids studio. The desk never asks for a Facebook password. */

export const FACEBOOK_CALLBACK_PATH = "/api/facebook/oauth/callback";
export const FACEBOOK_SETTING = "facebook_connection";
const SCOPES = ["pages_show_list", "pages_read_engagement", "pages_manage_posts"];

export function graphVersion(env = process.env.FACEBOOK_GRAPH_VERSION) {
  return env && /^v\d{1,2}\.\d$/.test(env) ? env : "v23.0";
}

export function facebookSetup(env: { appId?: string; appSecret?: string }) {
  const missing = [
    ["META_APP_ID", env.appId],
    ["META_APP_SECRET", env.appSecret],
  ]
    .filter((entry) => !entry[1])
    .map((entry) => entry[0] as string);
  return { ready: missing.length === 0, missing, passwordRequested: false };
}

export function facebookCallbackUri(origin: string) {
  return new URL(FACEBOOK_CALLBACK_PATH, origin).toString();
}

export function facebookAuthUrl(input: { appId: string; redirectUri: string; state: string; version?: string }) {
  const url = new URL(`https://www.facebook.com/${input.version || graphVersion()}/dialog/oauth`);
  url.searchParams.set("client_id", input.appId);
  url.searchParams.set("redirect_uri", input.redirectUri);
  url.searchParams.set("state", input.state);
  url.searchParams.set("response_type", "code");
  url.searchParams.set("scope", SCOPES.join(","));
  return url.toString();
}

export type FacebookPage = { id: string; name: string; token: string };

type GraphError = { error?: { message?: string } };

async function graphJson<T>(fetchImpl: typeof fetch, url: string) {
  let response: Response;
  try {
    response = await fetchImpl(url);
  } catch {
    return { ok: false as const, message: "Facebook could not be reached." };
  }
  const body = (await response.json().catch(() => null)) as (T & GraphError) | null;
  if (!response.ok || !body) return { ok: false as const, message: body?.error?.message || "Facebook refused the request." };
  return { ok: true as const, body };
}

/** Code → short-lived user token → long-lived user token → the Pages this person manages (with Page tokens that do not expire). */
export async function exchangeFacebookCode(input: {
  code: string;
  appId: string;
  appSecret: string;
  redirectUri: string;
  version?: string;
  fetchImpl?: typeof fetch;
}) {
  const fetchImpl = input.fetchImpl || fetch;
  const graph = `https://graph.facebook.com/${input.version || graphVersion()}`;
  const first = new URL(`${graph}/oauth/access_token`);
  first.searchParams.set("client_id", input.appId);
  first.searchParams.set("client_secret", input.appSecret);
  first.searchParams.set("redirect_uri", input.redirectUri);
  first.searchParams.set("code", input.code);
  const short = await graphJson<{ access_token?: string }>(fetchImpl, first.toString());
  if (!short.ok || !short.body.access_token) return { ok: false as const, message: short.ok ? "Facebook did not return a token." : short.message };
  const second = new URL(`${graph}/oauth/access_token`);
  second.searchParams.set("grant_type", "fb_exchange_token");
  second.searchParams.set("client_id", input.appId);
  second.searchParams.set("client_secret", input.appSecret);
  second.searchParams.set("fb_exchange_token", short.body.access_token);
  const long = await graphJson<{ access_token?: string }>(fetchImpl, second.toString());
  const userToken = long.ok && long.body.access_token ? long.body.access_token : short.body.access_token;
  const accounts = new URL(`${graph}/me/accounts`);
  accounts.searchParams.set("fields", "id,name,access_token");
  accounts.searchParams.set("limit", "50");
  accounts.searchParams.set("access_token", userToken);
  const listed = await graphJson<{ data?: Array<{ id?: string; name?: string; access_token?: string }> }>(fetchImpl, accounts.toString());
  if (!listed.ok) return { ok: false as const, message: listed.message };
  const pages: FacebookPage[] = (listed.body.data || [])
    .filter((page) => page.id && page.access_token)
    .map((page) => ({ id: String(page.id), name: String(page.name || "Facebook Page").slice(0, 120), token: String(page.access_token) }));
  if (!pages.length) return { ok: false as const, message: "No Facebook Page was shared. Create the Page first, then connect again and tick it." };
  return { ok: true as const, pages };
}

// ---------------- stored connection ----------------

/** What is saved on the desk and mirrored to the laptop. Only `payload` holds tokens, and it is encrypted. */
export type FacebookRecord = {
  status: "connected" | "disconnected";
  updatedAt: string;
  pageId: string | null;
  pageName: string | null;
  pages: Array<{ id: string; name: string }>;
  payload: string | null;
};

export function parseFacebookRecord(value: unknown): FacebookRecord | null {
  let raw = value;
  if (typeof raw === "string") {
    try {
      raw = JSON.parse(raw);
    } catch {
      return null;
    }
  }
  if (!raw || typeof raw !== "object") return null;
  const row = raw as Record<string, unknown>;
  const status = row.status === "connected" ? "connected" : row.status === "disconnected" ? "disconnected" : null;
  const updatedAt = typeof row.updatedAt === "string" ? row.updatedAt.slice(0, 40) : "";
  if (!status || updatedAt.length < 10) return null;
  const pages = Array.isArray(row.pages)
    ? row.pages
        .filter((page): page is { id: string; name: string } => Boolean(page) && typeof page.id === "string" && typeof page.name === "string")
        .slice(0, 50)
        .map((page) => ({ id: page.id.slice(0, 40), name: page.name.slice(0, 120) }))
    : [];
  const payload = typeof row.payload === "string" && row.payload.length < 40000 ? row.payload : null;
  if (status === "connected" && !payload) return null;
  return {
    status,
    updatedAt,
    pageId: typeof row.pageId === "string" ? row.pageId.slice(0, 40) : null,
    pageName: typeof row.pageName === "string" ? row.pageName.slice(0, 120) : null,
    pages,
    payload: status === "connected" ? payload : null,
  };
}

export function readFacebook(store: ShortsStore) {
  return parseFacebookRecord(store.setting(FACEBOOK_SETTING) || null);
}

/** A Page with one of these names is Dunya Ki Sair's, whatever its id. */
export const WHY_PAGE_NAME = /everyday\s*why|dunya\s*ki\s*sair|دنیا کی سیر/i;

/** The Dunya Ki Sair Page (written on Render) is never used for Faisal & Bunny videos. */
const whyPageId = () => whyFacebookPageId();

function choosePage(pages: Array<{ id: string; name: string }>, preferred?: string | null) {
  const kids = pages.filter((page) => page.id !== whyPageId() && !WHY_PAGE_NAME.test(page.name));
  return kids.find((page) => page.id === preferred) || kids.find((page) => /faisal/i.test(page.name) && /bunny/i.test(page.name)) || kids[0] || pages[0];
}

/** The Dunya Ki Sair Page and its token, if Facebook shared it. */
export function whyFacebookPage(store: ShortsStore) {
  const record = readFacebook(store);
  const id = whyPageId();
  if (!record || record.status !== "connected" || !record.payload || !id) return null;
  const opened = store.openSecret(record.payload);
  if (!opened) return null;
  try {
    // Facebook can give a Page a different id than the one shown on its About page, so the name is checked too.
    const pages = JSON.parse(opened) as FacebookPage[];
    const page = pages.find((item) => item.id === id) || pages.find((item) => WHY_PAGE_NAME.test(item.name));
    return page ? { pageId: page.id, pageName: page.name, token: page.token } : null;
  } catch {
    return null;
  }
}

export function saveFacebookPages(store: ShortsStore, pages: FacebookPage[], now = new Date()) {
  const previous = readFacebook(store);
  const listed = pages.map((page) => ({ id: page.id, name: page.name }));
  const chosen = choosePage(listed, previous?.pageId);
  const record: FacebookRecord = {
    status: "connected",
    updatedAt: now.toISOString(),
    pageId: chosen.id,
    pageName: chosen.name,
    pages: listed,
    payload: store.sealSecret(JSON.stringify(pages)),
  };
  store.setSetting(FACEBOOK_SETTING, JSON.stringify(record));
  return record;
}

export function selectFacebookPage(store: ShortsStore, pageId: string, now = new Date()) {
  const record = readFacebook(store);
  if (!record || record.status !== "connected") return { ok: false as const, message: "Facebook is not connected." };
  const page = record.pages.find((item) => item.id === pageId);
  if (!page) return { ok: false as const, message: "That Page is not in the connected list." };
  store.setSetting(FACEBOOK_SETTING, JSON.stringify({ ...record, pageId: page.id, pageName: page.name, updatedAt: now.toISOString() }));
  return { ok: true as const, message: `Videos will go to "${page.name}".` };
}

export function disconnectFacebook(store: ShortsStore, now = new Date()) {
  const record: FacebookRecord = { status: "disconnected", updatedAt: now.toISOString(), pageId: null, pageName: null, pages: [], payload: null };
  store.setSetting(FACEBOOK_SETTING, JSON.stringify(record));
}

/** The Page and its token for an upload, or null when Facebook is not usable. */
export function facebookPageToken(store: ShortsStore) {
  const record = readFacebook(store);
  if (!record || record.status !== "connected" || !record.payload || !record.pageId) return null;
  const opened = store.openSecret(record.payload);
  if (!opened) return null;
  try {
    const pages = JSON.parse(opened) as FacebookPage[];
    const page = pages.find((item) => item.id === record.pageId);
    if (page && (page.id === whyPageId() || /everyday\s*why/i.test(page.name))) return null;
    return page ? { pageId: page.id, pageName: page.name, token: page.token } : null;
  } catch {
    return null;
  }
}

/** The laptop keeps a copy, because Render's disk is wiped on restart. The newer record wins; a disconnect is newer too. */
export function restoreFacebookMirror(store: ShortsStore, incoming: unknown) {
  const record = parseFacebookRecord(incoming);
  if (!record) return false;
  const current = readFacebook(store);
  if (current && current.updatedAt >= record.updatedAt) return false;
  if (record.status === "connected" && (!record.payload || store.openSecret(record.payload) === null)) return false;
  store.setSetting(FACEBOOK_SETTING, JSON.stringify(record));
  return true;
}

// ---------------- last connect attempt, shown on the Social tab ----------------

export const FACEBOOK_ATTEMPT_SETTING = "facebook_last_attempt";

export function recordFacebookAttempt(store: ShortsStore, ok: boolean, message: string, now = new Date()) {
  store.setSetting(FACEBOOK_ATTEMPT_SETTING, JSON.stringify({ ok, message: message.slice(0, 500), at: now.toISOString() }));
}

export function lastFacebookAttempt(store: ShortsStore) {
  try {
    const value = JSON.parse(store.setting(FACEBOOK_ATTEMPT_SETTING) || "null") as { ok?: boolean; message?: string; at?: string } | null;
    if (!value || typeof value.message !== "string" || typeof value.at !== "string") return null;
    return { ok: Boolean(value.ok), message: value.message, at: value.at };
  } catch {
    return null;
  }
}
