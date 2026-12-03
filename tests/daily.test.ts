import { mkdtempSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { ShortsStore } from "../src/lib/shorts/db";
import { describeDailyRun, LESSON_COUNT, selectDailyTopics, startDailyRun } from "../src/lib/shorts/daily";
import { pollDesk } from "../src/lib/shorts/desk-poll";
import { refreshGoogleAccess } from "../src/lib/shorts/google-auth";
import type { TopicJob, VideoRecord } from "../src/lib/shorts/types";
import { workerUploadInstruction } from "../src/lib/shorts/worker-publish";

const stores: ShortsStore[] = [];

function openStore() {
  const dir = mkdtempSync(join(tmpdir(), "shorts-daily-"));
  const store = ShortsStore.open(join(dir, "desk.sqlite"), "test-secret-value");
  stores.push(store);
  const created = store.createChannel({ name: "Pilot explainers", niche: "careful explanations", dailyTarget: 3 });
  if (!created.ok) throw new Error(created.reason);
  return { store, channel: created.channel };
}

afterEach(() => {
  while (stores.length) stores.pop()?.close();
});

describe("daily run", () => {
  it("queues the full lesson list and can run again the same day", () => {
    const { store } = openStore();
    const first = startDailyRun(store, new Date("2026-11-30T00:00:00.000Z"));
    const second = startDailyRun(store, new Date("2026-11-30T02:00:00.000Z"));
    expect(first.ok && first.created).toBe(true);
    expect(second.ok && second.created).toBe(false);
    if (!first.ok || !second.ok) return;
    expect(second.message).not.toMatch(/target of|daily limit|Singapore day/i);
    const jobs = store.topicsInBatch(first.batchId);
    expect(jobs).toHaveLength(LESSON_COUNT);
    expect(new Set(jobs.map((job) => job.topic)).size).toBe(LESSON_COUNT);
    expect(jobs.every((job) => job.status === "pending")).toBe(true);
    expect(describeDailyRun(store, new Date("2026-11-30T02:00:00.000Z")).status).toBe("queued");
    expect(describeDailyRun(store, new Date("2026-11-30T02:00:00.000Z")).targetNote).toMatch(/no daily/i);
    for (const job of jobs) store.finishTopic(job.id, "done");
    const third = startDailyRun(store, new Date("2026-11-30T04:00:00.000Z"));
    expect(third.ok && third.created).toBe(true);
    expect(store.listTopics().filter((job) => job.status === "pending")).toHaveLength(LESSON_COUNT);
  });

  it("picks three different topics", () => {
    const topics = selectDailyTopics("2026-11-30", ["why a kettle lid rattles before the water boils"]);
    expect(topics).toHaveLength(3);
    expect(new Set(topics.map((item) => item.topic)).size).toBe(3);
    expect(topics.some((item) => item.topic.includes("kettle lid rattles"))).toBe(false);
  });

  it("reuses the refresh token and does not repeat it when authorization is revoked", async () => {
    const refreshed = await refreshGoogleAccess({
      accessToken: "old-access",
      refreshToken: "refresh-value",
      expiry: new Date(Date.now() - 5000).toISOString(),
      clientId: "client",
      clientSecret: "secret",
      fetchImpl: async () => new Response(JSON.stringify({ access_token: "new-access", expires_in: 3600 }), { status: 200 }),
    });
    expect(refreshed.ok).toBe(true);
    if (refreshed.ok) expect(refreshed.refreshToken).toBe("refresh-value");
    const revoked = await refreshGoogleAccess({
      accessToken: "old-access",
      refreshToken: "refresh-value",
      expiry: null,
      clientId: "client",
      clientSecret: "secret",
      fetchImpl: async () => new Response(JSON.stringify({ error: "invalid_grant" }), { status: 400 }),
    });
    expect(revoked.ok).toBe(false);
    if (!revoked.ok) {
      expect(revoked.revoked).toBe(true);
      expect(revoked.message).not.toContain("refresh-value");
    }
  });

  it("does not hand the worker an access token while auto-publishing is off", async () => {
    const { store, channel } = openStore();
    store.saveToken(channel.id, { accessToken: "stored-access-token", refreshToken: "stored-refresh-token", expiry: new Date(Date.now() + 3600_000).toISOString(), scope: "youtube" });
    const video = passedVideo(channel.id);
    store.insertVideo(video);
    const locked = await workerUploadInstruction(store, video.id, { clientId: "client", clientSecret: "secret" });
    expect(locked.upload).toBe(false);
    expect(JSON.stringify(locked)).not.toContain("stored-access-token");
    store.setSetting("upload_armed", "true");
    const armed = await workerUploadInstruction(store, video.id, { clientId: "client", clientSecret: "secret" });
    expect(armed.upload).toBe(true);
    if (armed.upload) expect(armed.accessToken).toBe("stored-access-token");
  });

  it("keeps an upload token out of the worker log", async () => {
    const secret = "worker-upload-token";
    const job: TopicJob = {
      id: "job-12345678",
      channelId: "channel",
      topic: "why a kettle lid rattles",
      sourceNotes: "A single click before the boil, heard at the handle.",
      angle: null,
      status: "claimed",
      createdAt: "2026-11-30T00:00:00.000Z",
      claimedAt: "2026-11-30T00:00:00.000Z",
      resultVideoId: null,
      batchId: null,
    };
    const result = await pollDesk({
      deskUrl: "https://desk.example",
      token: "desk-worker-token-ok",
      renderJob: async () => ({ ok: true, message: "Rendered on the laptop.", videoId: "video-12345678" }),
      uploadLocal: async () => ({ ok: true, youtubeVideoId: "yt123", url: "https://www.youtube.com/shorts/yt123" }),
      fetchImpl: (async (url: string | URL) => {
        const path = String(url);
        if (path.endsWith("/jobs")) return new Response(JSON.stringify({ jobs: [job] }), { status: 200 });
        if (path.endsWith("/publish")) return new Response(JSON.stringify({ upload: true, accessToken: secret }), { status: 200 });
        if (path.endsWith("/published")) return new Response(JSON.stringify({ ok: true }), { status: 200 });
        return new Response(JSON.stringify({ ok: true }), { status: 200 });
      }) as typeof fetch,
    });
    expect(result.message).toContain("Uploaded.");
    expect(result.message).not.toContain(secret);
  });
});

function passedVideo(channelId: string): VideoRecord {
  return {
    id: "video-12345678",
    channelId,
    title: "How a loose window rattles",
    topic: "how a loose window rattles when the wind changes",
    angle: "mechanism",
    status: "approved",
    script: "A plain explanation.",
    description: "A plain explanation.",
    tags: [],
    brief: null,
    scenes: [],
    contentIdentity: "daily-video",
    quality: { passed: true, blockedPublish: false, summary: "Checks passed.", checks: [] },
    error: null,
    filePath: null,
    thumbnailPath: null,
    captionsPath: null,
    youtubeVideoId: null,
    youtubeUrl: null,
    durationSec: 24,
    width: 1080,
    height: 1920,
    disclosure: "AI",
    createdAt: "2026-11-30T00:00:00.000Z",
    uploadedAt: null,
  };
}
