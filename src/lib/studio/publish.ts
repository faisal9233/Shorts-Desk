import type { ShortsStore } from "../shorts/db";
import { refreshGoogleAccess } from "../shorts/google-auth";
import { sgtDayKey } from "../shorts/time";
import { DEFAULT_DAILY_QUOTA, UPLOAD_QUOTA_COST } from "../shorts/types";
import type { StudioDb } from "./db";
import { applyWorkerUpdate, getRun, stepsOf, type StudioEnv } from "./engine";
import { facebookPageToken, graphVersion } from "./facebook";

export type StudioPlatform = "youtube" | "facebook";

export type StudioUploadInstruction =
  | { upload: false; message: string }
  | {
      upload: true;
      platform: "youtube";
      accessToken: string;
      video: { title: string; description: string; tags: string[]; categoryId: string; privacyStatus: "public"; selfDeclaredMadeForKids: true; containsSyntheticMedia: true };
    }
  | { upload: true; platform: "facebook"; accessToken: string; pageId: string; pageName: string; graphVersion: string; video: { title: string; description: string } };

/** Decides whether the laptop may upload today's finished video to one platform, and hands it a short-lived token if so. */
export async function studioUploadInstruction(
  db: StudioDb,
  store: ShortsStore,
  input: { runId: string; platform: StudioPlatform },
  env: StudioEnv & { clientId?: string; clientSecret?: string },
  now = new Date(),
  fetchImpl?: typeof fetch,
): Promise<StudioUploadInstruction> {
  const run = getRun(db, input.runId);
  if (!run) return { upload: false, message: "That video is not on the desk." };
  const step = stepsOf(db, run.id).find((item) => item.agent === input.platform);
  if (step?.status === "done") return { upload: false, message: "This video is already uploaded there." };
  if (run.status !== "made") return { upload: false, message: "The video has not passed the quality check yet." };
  const meta = run.output.meta;
  if (!meta) return { upload: false, message: "The title and description are missing." };
  const block = (message: string) => {
    applyWorkerUpdate(db, env, { runId: run.id, agent: input.platform, status: "blocked", message }, now);
    return { upload: false as const, message };
  };
  if (!store.uploadArmed()) return block("Uploads are locked. Type ARM UPLOADS once on the Social tab.");

  if (input.platform === "youtube") {
    const channel = store.listChannels().find((item) => item.activation === "pilot") || store.listChannels()[0];
    const stored = channel ? store.readToken(channel.id) : null;
    if (!channel || !stored) return block("YouTube is not connected.");
    const day = sgtDayKey(now);
    if (store.quotaUsed(day) + UPLOAD_QUOTA_COST > DEFAULT_DAILY_QUOTA) return block("Today's YouTube upload quota is used up. It resets tomorrow.");
    const refreshed = await refreshGoogleAccess({
      accessToken: stored.accessToken,
      refreshToken: stored.refreshToken,
      expiry: stored.expiry,
      clientId: env.clientId || "",
      clientSecret: env.clientSecret || "",
      now,
      fetchImpl,
    });
    if (!refreshed.ok) {
      if (refreshed.revoked) store.setConnection(channel.id, "needs_setup");
      return block(refreshed.message);
    }
    if (refreshed.refreshed) {
      store.saveToken(channel.id, { accessToken: refreshed.accessToken, refreshToken: refreshed.refreshToken, expiry: refreshed.expiry || undefined, scope: stored.scope }, now);
    }
    store.addQuota(day, UPLOAD_QUOTA_COST);
    applyWorkerUpdate(db, env, { runId: run.id, agent: "youtube", status: "active", message: "Uploading to YouTube." }, now);
    return {
      upload: true,
      platform: "youtube",
      accessToken: refreshed.accessToken,
      video: {
        title: meta.title.slice(0, 100),
        description: meta.description.slice(0, 4900),
        tags: meta.tags,
        categoryId: "27",
        privacyStatus: "public",
        selfDeclaredMadeForKids: true,
        containsSyntheticMedia: true,
      },
    };
  }

  const page = facebookPageToken(store);
  if (!page) return block("Facebook is not connected.");
  applyWorkerUpdate(db, env, { runId: run.id, agent: "facebook", status: "active", message: `Posting to the Facebook Page "${page.pageName}".` }, now);
  return {
    upload: true,
    platform: "facebook",
    accessToken: page.token,
    pageId: page.pageId,
    pageName: page.pageName,
    graphVersion: graphVersion(),
    video: { title: meta.title.slice(0, 250), description: meta.description.slice(0, 5000) },
  };
}
