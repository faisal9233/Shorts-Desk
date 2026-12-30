import { workerPresence } from "@/lib/shorts/connection-status";
import type { ShortsStore } from "@/lib/shorts/db";
import { sgtDayKey } from "@/lib/shorts/time";
import { DEFAULT_DAILY_QUOTA, UPLOAD_QUOTA_COST } from "@/lib/shorts/types";
import type { StudioDb } from "@/lib/studio/db";
import { graphVersion, whyFacebookPage } from "@/lib/studio/facebook";
import { canManageYoutube, youtubeIdOf, type Chapter } from "@/lib/studio/marketing";
import { MARKETING_QUOTA, youtubeAccess, type MarketingInstruction, type StudioPlatform, type StudioUploadInstruction } from "@/lib/studio/publish";
import { whyEpisodeFor, whyTopicByNo } from "./catalog";
import { findWhyChannel, readWhySocial } from "./channel";
import { getWhyRun, markWhyStep, mayPublish, whyStepsOf, type WhyEnv } from "./engine";
import { WHY_LABELS, whyFacebookCaption, whyPlaylist, whyShortMeta } from "./meta";
import { youtubeTags } from "../studio/youtube-tags";

type Keys = { clientId?: string; clientSecret?: string };

/** Live facts for Dunya Ki Sair: its own YouTube channel record, its own Facebook page, and the shared laptop. */
export function whyEnv(store: ShortsStore, now = new Date()): WhyEnv {
  const worker = workerPresence(store.setting("worker_last_seen") || null, now.getTime());
  return { youtubeConnected: readWhySocial(store).ready, facebookConnected: Boolean(whyFacebookPage(store)), workerOnline: worker.label === "Running" };
}

/** Decides whether the laptop may upload a finished Dunya Ki Sair video, and hands it a short-lived token if so. */
export async function whyUploadInstruction(
  db: StudioDb,
  store: ShortsStore,
  input: { runId: string; platform: StudioPlatform },
  keys: Keys,
  now = new Date(),
  fetchImpl?: typeof fetch,
): Promise<StudioUploadInstruction> {
  const run = getWhyRun(db, input.runId);
  if (!run) return { upload: false, message: "That video is not on the desk." };
  if (whyStepsOf(db, run.id).find((step) => step.agent === input.platform)?.status === "done") return { upload: false, message: "This video is already uploaded there." };
  if (run.status !== "made") return { upload: false, message: "The video has not passed the quality check yet." };
  const meta = run.output.meta;
  if (!meta) return { upload: false, message: "The title and description are missing." };
  const block = (message: string) => {
    markWhyStep(db, run.id, input.platform, "blocked", message, now);
    return { upload: false as const, message };
  };
  if (!mayPublish(db, run)) return block("Waiting for your OK on the Home page.");
  if (!store.uploadArmed()) return block("Uploads are locked. Type ARM UPLOADS once on the Social tab.");

  if (input.platform === "youtube") {
    const social = readWhySocial(store);
    const channel = findWhyChannel(store);
    if (!channel || !social.connected) return block("The Dunya Ki Sair channel is not connected. Connect it on the Social tab.");
    if (!social.ready) return block(social.detail);
    const day = sgtDayKey(now);
    if (store.quotaUsed(day) + UPLOAD_QUOTA_COST > DEFAULT_DAILY_QUOTA) return block("Today's YouTube upload quota is used up. It resets tomorrow.");
    const access = await youtubeAccess(store, keys, now, fetchImpl, channel.id);
    if (!access.ok) return block(access.message);
    store.addQuota(day, UPLOAD_QUOTA_COST);
    markWhyStep(db, run.id, "youtube", "active", "Uploading to the Dunya Ki Sair channel.", now);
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
        selfDeclaredMadeForKids: false,
        containsSyntheticMedia: true,
        defaultLanguage: "ur",
      },
    };
  }

  const page = whyFacebookPage(store);
  if (!page) return block("The Dunya Ki Sair Facebook page is not connected. Reconnect Facebook on the Social tab and tick the Dunya Ki Sair page.");
  markWhyStep(db, run.id, "facebook", "active", `Posting to the Facebook page "${page.pageName}".`, now);
  return {
    upload: true,
    platform: "facebook",
    accessToken: page.token,
    pageId: page.pageId,
    pageName: page.pageName,
    graphVersion: graphVersion(),
    video: { title: meta.title.slice(0, 250), description: whyFacebookCaption(meta, run.output.youtubeUrl) },
  };
}

/** After the YouTube upload: the playlist, the Short and the real chapters, on the Dunya Ki Sair channel. */
export async function whyMarketingInstruction(
  db: StudioDb,
  store: ShortsStore,
  input: { runId: string; chapters: Chapter[]; short: boolean },
  keys: Keys,
  now = new Date(),
  fetchImpl?: typeof fetch,
): Promise<MarketingInstruction> {
  const run = getWhyRun(db, input.runId);
  if (!run) return { marketing: false, message: "That video is not on the desk." };
  if (whyStepsOf(db, run.id).find((step) => step.agent === "marketing")?.status === "done") return { marketing: false, done: true, message: "Marketing is already done for this video." };
  const videoId = youtubeIdOf(run.output.youtubeUrl);
  const meta = run.output.meta;
  const topic = whyTopicByNo(run.topicNo);
  const episode = whyEpisodeFor(run.topicNo);
  if (!videoId || !run.output.youtubeUrl) return { marketing: false, message: "The Marketing Agent waits for the YouTube upload." };
  if (!meta || !topic || !episode) return { marketing: false, message: "The title and description are missing." };
  const block = (message: string) => {
    markWhyStep(db, run.id, "marketing", "blocked", message, now);
    return { marketing: false as const, message };
  };
  if (!store.uploadArmed()) return block("Uploads are locked. Type ARM UPLOADS once on the Social tab.");
  const channel = findWhyChannel(store);
  if (!channel) return block("The Dunya Ki Sair channel is not connected.");
  const day = sgtDayKey(now);
  const cost = MARKETING_QUOTA.base + (input.short ? MARKETING_QUOTA.short : 0);
  if (store.quotaUsed(day) + cost > DEFAULT_DAILY_QUOTA) return block("Today's YouTube quota is used up. The Marketing Agent tries again tomorrow.");
  const access = await youtubeAccess(store, keys, now, fetchImpl, channel.id);
  if (!access.ok) return block(access.message);
  if (!canManageYoutube(access.scope)) return block("Connect the Dunya Ki Sair channel again once and allow every box, so playlists, the Short and chapters can be added.");
  store.addQuota(day, cost);
  markWhyStep(db, run.id, "marketing", "active", "Adding the playlist, the Short and the chapters.", now);
  return {
    marketing: true,
    accessToken: access.accessToken,
    videoId,
    videoUrl: run.output.youtubeUrl,
    video: { title: meta.title.slice(0, 100), description: meta.description, tags: youtubeTags(meta.tags), hashtags: meta.hashtags, categoryId: "27", defaultLanguage: "ur" },
    playlist: whyPlaylist(topic),
    short: input.short ? whyShortMeta(topic, episode, meta, run.output.youtubeUrl) : null,
    chapters: input.chapters,
    madeForKids: false,
    labels: WHY_LABELS,
  };
}
