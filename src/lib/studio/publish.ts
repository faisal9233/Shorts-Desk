import type { ShortsStore } from "../shorts/db";
import { refreshGoogleAccess } from "../shorts/google-auth";
import { sgtDayKey } from "../shorts/time";
import { DEFAULT_DAILY_QUOTA, UPLOAD_QUOTA_COST } from "../shorts/types";
import type { StudioDb } from "./db";
import { applyWorkerUpdate, getRun, stepsOf, type StudioEnv } from "./engine";
import { facebookPageToken, graphVersion } from "./facebook";
import { canManageYoutube, facebookCaption, mentionsProphet, playlistFor, shortMeta, youtubeIdOf, type Chapter } from "./marketing";
import { lessonFor } from "./lessons";
import { topicByNo } from "./topics";
import { kidsChannel, uploadRefusal } from "@/lib/why/channel";
import { youtubeTags } from "./youtube-tags";

export type StudioPlatform = "youtube" | "facebook";

export type StudioUploadInstruction =
  | { upload: false; message: string }
  | {
      upload: true;
      platform: "youtube";
      accessToken: string;
      video: {
        title: string;
        description: string;
        tags: string[];
        categoryId: string;
        privacyStatus: "public";
        selfDeclaredMadeForKids: boolean;
        containsSyntheticMedia: true;
        defaultLanguage?: string;
      };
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
    const day = sgtDayKey(now);
    if (store.quotaUsed(day) + UPLOAD_QUOTA_COST > DEFAULT_DAILY_QUOTA) return block("Today's YouTube upload quota is used up. It resets tomorrow.");
    const access = await youtubeAccess(store, env, now, fetchImpl);
    if (!access.ok) return block(access.message);
    store.addQuota(day, UPLOAD_QUOTA_COST);
    applyWorkerUpdate(db, env, { runId: run.id, agent: "youtube", status: "active", message: "Uploading to YouTube." }, now);
    return {
      upload: true,
      platform: "youtube",
      accessToken: access.accessToken,
      video: {
        title: meta.title.slice(0, 100),
        description: meta.description.slice(0, 4900),
        tags: youtubeTags(meta.tags),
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
    video: { title: meta.title.slice(0, 250), description: facebookCaption(meta, run.output.youtubeUrl) },
  };
}

/** A fresh YouTube access token from the desk's saved OAuth token, and the permissions it carries. */
export async function youtubeAccess(store: ShortsStore, env: { clientId?: string; clientSecret?: string }, now: Date, fetchImpl?: typeof fetch, deskChannelId?: string) {
  const channel = deskChannelId ? store.getChannel(deskChannelId) : kidsChannel(store);
  const stored = channel ? store.readToken(channel.id) : null;
  if (!channel || !stored) return { ok: false as const, message: "YouTube is not connected." };
  const refusal = uploadRefusal(store, channel.id);
  if (refusal) return { ok: false as const, message: refusal };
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
    return { ok: false as const, message: refreshed.message };
  }
  if (refreshed.refreshed) {
    store.saveToken(channel.id, { accessToken: refreshed.accessToken, refreshToken: refreshed.refreshToken, expiry: refreshed.expiry || undefined, scope: stored.scope }, now);
  }
  return { ok: true as const, accessToken: refreshed.accessToken, scope: stored.scope || "" };
}

/** YouTube quota units the Marketing Agent spends: playlist lookups and edits, the description, and the Short's upload. */
export const MARKETING_QUOTA = { base: 200, short: UPLOAD_QUOTA_COST };

export type MarketingInstruction =
  | { marketing: false; message: string; done?: boolean }
  | {
      marketing: true;
      accessToken: string;
      videoId: string;
      videoUrl: string;
      video: { title: string; description: string; tags: string[]; hashtags: string[]; categoryId: string; defaultLanguage?: string };
      /** Whether the Short is declared Made for Kids (the kids channel) or not (Dunya Ki Sair). */
      madeForKids?: boolean;
      /** The words around the links in the final description (Dunya Ki Sair writes them in Urdu). */
      labels?: { shortLabel?: string; moreLabel?: string; chaptersLabel?: string };
      playlist: { title: string; description: string };
      short: { title: string; description: string; tags: string[] } | null;
      chapters: Chapter[];
    };

/** After the YouTube upload: hands the laptop what it needs to add the playlist, the Short and the chapters. */
export async function studioMarketingInstruction(
  db: StudioDb,
  store: ShortsStore,
  input: { runId: string; chapters: Chapter[]; short: boolean },
  env: StudioEnv & { clientId?: string; clientSecret?: string },
  now = new Date(),
  fetchImpl?: typeof fetch,
): Promise<MarketingInstruction> {
  const run = getRun(db, input.runId);
  if (!run) return { marketing: false, message: "That video is not on the desk." };
  const step = stepsOf(db, run.id).find((item) => item.agent === "marketing");
  if (step?.status === "done") return { marketing: false, done: true, message: "Marketing is already done for this video." };
  const videoId = youtubeIdOf(run.output.youtubeUrl);
  const meta = run.output.meta;
  const topic = topicByNo(run.topicNo);
  if (!videoId || !run.output.youtubeUrl) return { marketing: false, message: "The Marketing Agent waits for the YouTube upload." };
  if (!meta || !topic) return { marketing: false, message: "The title and description are missing." };
  const block = (message: string) => {
    applyWorkerUpdate(db, env, { runId: run.id, agent: "marketing", status: "blocked", message }, now);
    return { marketing: false as const, message };
  };
  if (!store.uploadArmed()) return block("Uploads are locked. Type ARM UPLOADS once on the Social tab.");
  const lesson = lessonFor(topic.no);
  const short = input.short && !mentionsProphet([topic.title, topic.learn, ...(lesson?.song || [])]);
  const day = sgtDayKey(now);
  const cost = MARKETING_QUOTA.base + (short ? MARKETING_QUOTA.short : 0);
  if (store.quotaUsed(day) + cost > DEFAULT_DAILY_QUOTA) return block("Today's YouTube quota is used up. The Marketing Agent tries again tomorrow.");
  const access = await youtubeAccess(store, env, now, fetchImpl);
  if (!access.ok) return block(access.message);
  if (!canManageYoutube(access.scope)) {
    return block("Reconnect YouTube once on the Social tab: the Marketing Agent needs permission to add playlists, the Short and the chapters.");
  }
  store.addQuota(day, cost);
  applyWorkerUpdate(db, env, { runId: run.id, agent: "marketing", status: "active", message: "Adding the playlist, the Short and the chapters." }, now);
  return {
    marketing: true,
    accessToken: access.accessToken,
    videoId,
    videoUrl: run.output.youtubeUrl,
    video: { title: meta.title.slice(0, 100), description: meta.description, tags: youtubeTags(meta.tags), hashtags: meta.hashtags, categoryId: "27" },
    playlist: playlistFor(topic),
    short: short ? shortMeta(topic, meta, run.output.youtubeUrl) : null,
    chapters: input.chapters,
  };
}
