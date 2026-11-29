import type { ShortsStore } from "./db";
import { refreshGoogleAccess } from "./google-auth";
import { publishingDecision } from "./publish";
import { sgtDayKey, startOfSgtDay } from "./time";
import { UPLOAD_QUOTA_COST } from "./types";

export async function workerUploadInstruction(store: ShortsStore, videoId: string, env: { clientId?: string; clientSecret?: string }, now = new Date(), fetchImpl?: typeof fetch) {
  const video = store.getVideo(videoId);
  const channel = video ? store.getChannel(video.channelId) : null;
  if (!video || !channel) return { upload: false as const, message: "That Short is not on the desk." };
  const publishedToday = store.listVideos().filter((item) => item.channelId === channel.id && item.status === "published" && item.uploadedAt && new Date(item.uploadedAt).getTime() >= startOfSgtDay(now).getTime()).length;
  const decision = publishingDecision({
    qualityPassed: Boolean(video.quality?.passed),
    oauthConnected: store.hasToken(channel.id),
    uploadArmed: store.uploadArmed(),
    quotaUsed: store.quotaUsed(sgtDayKey(now)),
    publishedToday,
    dailyTarget: channel.dailyTarget,
    channelActive: channel.activation === "pilot",
    fileReady: true,
  });
  if (!decision.allow) return { upload: false as const, message: decision.reason };
  const stored = store.readToken(channel.id);
  if (!stored) return { upload: false as const, message: "YouTube needs to be connected once. Nothing was uploaded." };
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
    return { upload: false as const, message: refreshed.message };
  }
  if (refreshed.refreshed) {
    store.saveToken(channel.id, { accessToken: refreshed.accessToken, refreshToken: refreshed.refreshToken, expiry: refreshed.expiry || undefined, scope: stored.scope }, now);
  }
  return { upload: true as const, accessToken: refreshed.accessToken, quotaCost: decision.quotaCost || UPLOAD_QUOTA_COST };
}

export function recordWorkerUpload(
  store: ShortsStore,
  input: { videoId: string; ok: boolean; youtubeVideoId?: string; url?: string; error?: string; quota?: boolean },
  now = new Date(),
) {
  const video = store.getVideo(input.videoId);
  const channel = video ? store.getChannel(video.channelId) : null;
  if (!video || !channel) return { ok: false as const, message: "That Short is not on the desk." };
  if (video.status === "published") return { ok: true as const, message: "This Short is already published.", url: video.youtubeUrl };
  if (!input.ok) {
    const reason = (input.error || "YouTube did not accept the Short.").slice(0, 500);
    if (/invalid_grant|authError|Invalid Credentials|unauthorized/i.test(reason)) store.setConnection(channel.id, "needs_setup");
    if (video.status === "approved" || video.status === "paused" || video.status === "publishing") {
      store.transition(input.videoId, input.quota ? "paused" : "failed", { error: reason });
    } else store.saveFields(input.videoId, { error: reason });
    return { ok: false as const, message: reason };
  }
  if (!input.youtubeVideoId || !input.url) return { ok: false as const, message: "YouTube did not return a video link." };
  if (video.status === "approved" || video.status === "paused") store.transition(input.videoId, "publishing");
  store.addQuota(sgtDayKey(now), UPLOAD_QUOTA_COST);
  store.transition(input.videoId, "published", { youtubeVideoId: input.youtubeVideoId, youtubeUrl: input.url, uploadedAt: now.toISOString(), error: null });
  store.enqueue(input.videoId, "done", "YouTube returned a video id.", now);
  return { ok: true as const, message: "Uploaded.", url: input.url };
}
