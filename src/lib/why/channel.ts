import type { ShortsStore } from "@/lib/shorts/db";
import type { OauthMirror } from "@/lib/shorts/oauth-backup";
import { canManageYoutube } from "@/lib/studio/marketing";

/**
 * Dunya Ki Sair has its own YouTube channel and Facebook Page, kept apart from Faisal & Bunny.
 * The owner writes the real ids on Render; the desk refuses a connection that does not match them.
 */
export const WHY_CHANNEL_NAME = "Dunya Ki Sair";
export const WHY_ENV = {
  youtube: "DUNYA_KI_SAIR_YOUTUBE_CHANNEL_ID",
  facebook: "DUNYA_KI_SAIR_FACEBOOK_PAGE_ID",
  kidsYoutube: "KIDS_YOUTUBE_CHANNEL_ID",
} as const;

const read = (name: string) => process.env[name]?.trim() || null;
/** The channel's earlier names, still read if a desk was set up with them. */
const OLD_ENV = { youtube: "EVERYDAY_WHY_YOUTUBE_CHANNEL_ID", facebook: "EVERYDAY_WHY_FACEBOOK_PAGE_ID" } as const;
export const whyYoutubeId = () => read(WHY_ENV.youtube) || read(OLD_ENV.youtube);
export const whyFacebookPageId = () => read(WHY_ENV.facebook) || read(OLD_ENV.facebook);
export const kidsYoutubeId = () => read(WHY_ENV.kidsYoutube);

/** The desk's record for the Dunya Ki Sair channel. Made once; never the kids pilot. */
export function ensureWhyChannel(store: ShortsStore) {
  const found = store.listChannels().find((channel) => channel.name === WHY_CHANNEL_NAME);
  if (found) return found;
  const made = store.createChannel({ name: WHY_CHANNEL_NAME, niche: "Urdu documentaries about places of the world", dailyTarget: 1 });
  if (!made.ok) throw new Error(made.reason);
  return made.channel;
}

export function findWhyChannel(store: ShortsStore) {
  return store.listChannels().find((channel) => channel.name === WHY_CHANNEL_NAME) || null;
}

/** Which YouTube channel each desk record is allowed to hold. Null means no rule was written on Render. */
export function expectedYoutubeId(store: ShortsStore, deskChannelId: string) {
  const channel = store.getChannel(deskChannelId);
  if (!channel) return null;
  return channel.name === WHY_CHANNEL_NAME ? whyYoutubeId() : kidsYoutubeId();
}

/**
 * Checks a fresh connection. The YouTube channel that Google gave must be the one written on Render,
 * and the kids channel may never hold the Dunya Ki Sair channel (or the other way round).
 */
export function checkConnectedChannel(store: ShortsStore, deskChannelId: string, youtubeChannelId: string | null) {
  const channel = store.getChannel(deskChannelId);
  if (!channel) return { ok: false as const, message: "That channel is not on the desk." };
  const isWhy = channel.name === WHY_CHANNEL_NAME;
  const label = isWhy ? WHY_CHANNEL_NAME : "Faisal & Bunny";
  if (!youtubeChannelId) return { ok: false as const, message: `Google did not say which channel was chosen, so the ${label} connection was not kept. Try again.` };
  const expected = isWhy ? whyYoutubeId() : kidsYoutubeId();
  const forbidden = isWhy ? kidsYoutubeId() : whyYoutubeId();
  if (expected && youtubeChannelId !== expected) {
    return { ok: false as const, message: `The chosen YouTube channel (${youtubeChannelId}) is not ${label} (${expected}). Nothing was kept. Connect again and pick ${label}.` };
  }
  if (forbidden && youtubeChannelId === forbidden) {
    return { ok: false as const, message: `That is the other channel, not ${label}. Nothing was kept. Connect again and pick ${label}.` };
  }
  const other = store.listChannels().find((item) => item.id !== channel.id && item.youtubeChannelId === youtubeChannelId);
  if (other) return { ok: false as const, message: `That YouTube channel is already connected as ${other.name}. Nothing was kept.` };
  return { ok: true as const, message: `${label} is connected.` };
}

/**
 * The laptop's saved connections come back after Render restarts with new desk ids.
 * Send the Dunya Ki Sair connection to the Dunya Ki Sair record, so it can never land on the kids channel.
 */
export function routeMirror(store: ShortsStore, item: OauthMirror): OauthMirror | null {
  const why = whyYoutubeId();
  const kids = kidsYoutubeId();
  const target = store.getChannel(item.deskChannelId);
  const forWhy = item.deskChannelName === WHY_CHANNEL_NAME || target?.name === WHY_CHANNEL_NAME || Boolean(why && item.youtubeChannelId === why);
  if (forWhy) {
    // An Dunya Ki Sair connection only ever goes back to the Dunya Ki Sair record, and only if it is the right channel.
    if (why && item.youtubeChannelId !== why) return null;
    if (kids && item.youtubeChannelId === kids) return null;
    return { ...item, deskChannelId: ensureWhyChannel(store).id };
  }
  if (why && item.youtubeChannelId === why) return null;
  if (kids && item.youtubeChannelId && item.youtubeChannelId !== kids) return null;
  return item;
}

/** What the Social tab shows for Dunya Ki Sair. */
export function readWhySocial(store: ShortsStore) {
  const channel = findWhyChannel(store);
  const connected = Boolean(channel && store.hasToken(channel.id));
  const scope = connected && channel ? store.readToken(channel.id)?.scope || "" : "";
  const expected = whyYoutubeId();
  const actual = channel?.youtubeChannelId || null;
  const matches = Boolean(connected && actual && (!expected || actual === expected));
  let detail: string;
  if (!expected) detail = `Write the Dunya Ki Sair channel id (it starts with UC) on Render as ${WHY_ENV.youtube}. Then connect.`;
  else if (!connected) detail = "Not connected yet. Click Connect, sign in with the Gmail that owns Dunya Ki Sair, and pick the Dunya Ki Sair channel.";
  else if (!matches) detail = `The connected channel (${actual || "unknown"}) is not ${expected}. Connect again and pick Dunya Ki Sair.`;
  else if (!canManageYoutube(scope)) detail = "Connected, but without the full YouTube permission. Connect again once and allow every box.";
  else detail = `Connected to ${actual}. Videos go only to this channel, by themselves after the quality check.`;
  return {
    channelId: channel?.id || null,
    connected,
    ready: matches && canManageYoutube(scope),
    expected,
    actual,
    label: !connected ? "Not connected" : matches ? (canManageYoutube(scope) ? "Connected" : "Connect again once") : "Wrong channel",
    detail,
    facebookPageId: whyFacebookPageId(),
  };
}

/** The Faisal & Bunny record: the pilot, and never the Dunya Ki Sair record. */
export function kidsChannel(store: ShortsStore) {
  const channels = store.listChannels().filter((channel) => channel.name !== WHY_CHANNEL_NAME);
  return channels.find((channel) => channel.activation === "pilot") || channels[0] || null;
}

/** Null when this desk record may upload; otherwise why it may not (it holds the other studio's channel). */
export function uploadRefusal(store: ShortsStore, deskChannelId: string) {
  const channel = store.getChannel(deskChannelId);
  if (!channel) return "That channel is not on the desk.";
  const isWhy = channel.name === WHY_CHANNEL_NAME;
  const actual = channel.youtubeChannelId;
  const expected = isWhy ? whyYoutubeId() : kidsYoutubeId();
  const forbidden = isWhy ? kidsYoutubeId() : whyYoutubeId();
  const label = isWhy ? WHY_CHANNEL_NAME : "Faisal & Bunny";
  if (actual && forbidden && actual === forbidden) return `The ${label} connection points at the other channel. Nothing was uploaded. Connect ${label} again and pick the right channel.`;
  if (actual && expected && actual !== expected) return `The ${label} connection is not the channel written on Render (${expected}). Nothing was uploaded. Connect again and pick ${label}.`;
  if (isWhy && !actual) return "Google has not said which channel Dunya Ki Sair is connected to. Nothing was uploaded. Connect Dunya Ki Sair again.";
  return null;
}
