import { workerPresence } from "../shorts/connection-status";
import { getStore } from "../shorts/runtime";
import { openStudioDb, type StudioDb } from "./db";
import { checkConnections, type StudioEnv } from "./engine";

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

function facebookRow(db: StudioDb) {
  return db.prepare("SELECT status, detail FROM social WHERE platform = 'facebook'").get() as { status: string; detail: string } | undefined;
}

/** Live connection facts: YouTube from the desk's saved OAuth token, Facebook from the studio, the laptop from its last check-in. */
export function readSocial(db: StudioDb, now = new Date()) {
  const store = getStore();
  const channel = store.listChannels().find((item) => item.activation === "pilot") || store.listChannels()[0];
  const youtubeConnected = Boolean(channel && store.hasToken(channel.id));
  const fb = facebookRow(db);
  const facebookConnected = fb?.status === "connected";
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
      detail: facebookConnected ? fb?.detail || "The Facebook page is connected." : "Facebook page connection is the next build step. Nothing is posted until it is connected.",
    },
  ];
  const env: StudioEnv = { youtubeConnected, facebookConnected, workerOnline: worker.label === "Running" };
  return { social, env, worker };
}

/** Reads the environment and refreshes the connection issues before a page is drawn. */
export function studioContext(db: StudioDb, now = new Date()) {
  const facts = readSocial(db, now);
  checkConnections(db, facts.env, now);
  return facts;
}
