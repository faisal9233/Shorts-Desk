import { whyFacebookPageId } from "@/lib/why/channel";
import { WHY_PAGE_NAME } from "@/lib/studio/facebook";
import { workerPresence } from "../shorts/connection-status";
import { getStore } from "../shorts/runtime";
import { openStudioDb, type StudioDb } from "./db";
import { checkConnections, type StudioEnv } from "./engine";
import { facebookSetup, lastFacebookAttempt, readFacebook } from "./facebook";
import { canManageYoutube } from "./marketing";
import { googleClientId, googleClientSecret, metaAppId, metaAppSecret } from "@/lib/app-keys";
import { kidsChannel } from "@/lib/why/channel";

export type SocialState = {
  platform: "youtube" | "facebook";
  label: string;
  connected: boolean;
  detail: string;
};

/** Opens the studio database for one request and closes it afterwards. */
export function withStudio<T>(work: (db: StudioDb) => T): T {
  const db = openStudioDb();
  try {
    return work(db);
  } finally {
    db.close();
  }
}

/** Live connection facts: YouTube from the desk's saved OAuth token, Facebook from the studio, the laptop from its last check-in. */
export function readSocial(db: StudioDb, now = new Date()) {
  const store = getStore();
  const channel = kidsChannel(store);
  const youtubeConnected = Boolean(channel && store.hasToken(channel.id));
  const youtubeScope = youtubeConnected && channel ? store.readToken(channel.id)?.scope || "" : "";
  const youtubeMarketing = youtubeConnected && canManageYoutube(youtubeScope);
  const fb = readFacebook(store);
  const facebookConnected = fb?.status === "connected" && Boolean(fb.pageId);
  const worker = workerPresence(store.setting("worker_last_seen") || null, now.getTime());
  const social: SocialState[] = [
    {
      platform: "youtube",
      label: youtubeConnected ? (youtubeMarketing ? "Connected" : "Connect again once") : "Not connected",
      connected: youtubeConnected,
      detail: youtubeConnected
        ? youtubeMarketing
          ? `Channel "${channel?.name || "YouTube"}" is connected. Videos upload as Made for Kids; the Marketing Agent adds playlists, the Short and chapters.`
          : `Channel "${channel?.name || "YouTube"}" is connected for uploads. Press "Connect again" once so the Marketing Agent may add playlists, the Short and chapters.`
        : "Connect once with Google. The desk never asks for your Google password.",
    },
    {
      platform: "facebook",
      label: facebookConnected ? "Connected" : "Not connected",
      connected: facebookConnected,
      detail: facebookConnected
        ? `Page "${fb?.pageName}" is connected. Videos are posted there.`
        : "Connect once with Facebook. The desk never asks for your Facebook password.",
    },
  ];
  const setup = {
    youtubeChannelId: channel?.id || null,
    youtubeChannelName: channel?.name || null,
    googleReady: Boolean(googleClientId() && googleClientSecret()),
    facebookMissing: facebookSetup({ appId: metaAppId(), appSecret: metaAppSecret() }).missing,
    facebookPages: fb?.status === "connected" ? fb.pages.filter((page) => page.id !== whyFacebookPageId() && !WHY_PAGE_NAME.test(page.name)) : [],
    facebookPageId: fb?.status === "connected" ? fb.pageId : null,
    uploadsArmed: store.uploadArmed(),
    youtubeMarketing,
    facebookAttempt: lastFacebookAttempt(store),
    facebookUpdatedAt: fb?.updatedAt || null,
  };
  const env: StudioEnv = { youtubeConnected, facebookConnected, workerOnline: worker.label === "Running" };
  return { social, env, worker, setup };
}

/** Reads the environment and refreshes the connection issues before a page is drawn. */
export function studioContext(db: StudioDb, now = new Date()) {
  const facts = readSocial(db, now);
  checkConnections(db, facts.env, now);
  return facts;
}
