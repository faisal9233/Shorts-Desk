import { workerPresence } from "../shorts/connection-status";
import { getStore } from "../shorts/runtime";
import { openStudioDb, type StudioDb } from "./db";
import { checkConnections, type StudioEnv } from "./engine";
import { facebookSetup, lastFacebookAttempt, readFacebook } from "./facebook";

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
  const channel = store.listChannels().find((item) => item.activation === "pilot") || store.listChannels()[0];
  const youtubeConnected = Boolean(channel && store.hasToken(channel.id));
  const fb = readFacebook(store);
  const facebookConnected = fb?.status === "connected" && Boolean(fb.pageId);
  const worker = workerPresence(store.setting("worker_last_seen") || null, now.getTime());
  const social: SocialState[] = [
    {
      platform: "youtube",
      label: youtubeConnected ? "Connected" : "Not connected",
      connected: youtubeConnected,
      detail: youtubeConnected
        ? `Channel "${channel?.name || "YouTube"}" is connected. Videos upload as Made for Kids.`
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
    googleReady: Boolean(process.env.GOOGLE_CLIENT_ID && process.env.GOOGLE_CLIENT_SECRET),
    facebookMissing: facebookSetup({ appId: process.env.FACEBOOK_APP_ID, appSecret: process.env.FACEBOOK_APP_SECRET }).missing,
    facebookPages: fb?.status === "connected" ? fb.pages : [],
    facebookPageId: fb?.status === "connected" ? fb.pageId : null,
    uploadsArmed: store.uploadArmed(),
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
