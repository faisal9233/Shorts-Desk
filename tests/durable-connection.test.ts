import { mkdtempSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { POST as heartbeat } from "../src/app/api/worker/heartbeat/route";
import { describeDailyRun, LESSON_COUNT, startDailyRun } from "../src/lib/shorts/daily";
import { ShortsStore } from "../src/lib/shorts/db";
import { refreshGoogleAccess } from "../src/lib/shorts/google-auth";
import { writeOauthBackup } from "../src/lib/shorts/oauth-backup";
import { getStore, resetStoreForTests } from "../src/lib/shorts/runtime";
import { resetGeneratedWork } from "../src/lib/shorts/reset-videos";
import { youtubeRevoked } from "../src/lib/shorts/connection-status";
import type { VideoRecord } from "../src/lib/shorts/types";
import { recordWorkerUpload } from "../src/lib/shorts/worker-publish";

const secret = "durable-connection-secret";
const refresh = "refresh-token-not-for-logs";
const stores: ShortsStore[] = [];

afterEach(() => {
  while (stores.length) stores.pop()?.close();
  resetStoreForTests();
  delete process.env.SHORTS_DB_PATH;
  delete process.env.TOKEN_SECRET;
  delete process.env.WORKER_TOKEN;
});

describe("durable YouTube connection and daily target", () => {
  it("queues the full lesson list for any saved count and resets the display count at Singapore midnight", () => {
    for (const target of [3, 5, 10, 40]) {
      const { store, channel } = openStore(target);
      const now = new Date("2026-11-30T02:00:00.000Z");
      const first = startDailyRun(store, now);
      const second = startDailyRun(store, now);
      expect(first.ok && first.created).toBe(true);
      expect(second.ok && second.created).toBe(false);
      if (!first.ok) continue;
      const jobs = store.topicsInBatch(first.batchId);
      expect(jobs).toHaveLength(LESSON_COUNT);
      expect(new Set(jobs.map((job) => job.topic)).size).toBe(LESSON_COUNT);
      expect(store.getChannel(channel.id)?.dailyTarget).toBe(target);
    }
    const { store, channel } = openStore(5);
    store.insertVideo(sample(channel.id, "failed", "2026-11-30T02:00:00.000Z"));
    expect(store.slotsUsed(channel.id, new Date("2026-11-30T03:00:00.000Z"))).toBe(0);
    expect(describeDailyRun(store, new Date("2026-11-30T03:00:00.000Z")).failedCount).toBe(1);
    store.insertVideo({ ...sample(channel.id, "approved", "2026-11-28T02:00:00.000Z"), id: "video-yesterday1" });
    expect(store.slotsUsed(channel.id, new Date("2026-11-28T16:30:00.000Z"))).toBe(0);
  });

  it("keeps the encrypted refresh token after reset, restart, and a fresh deployment database", async () => {
    const dir = mkdtempSync(join(tmpdir(), "shorts-durable-"));
    const path = join(dir, "desk.sqlite");
    const first = ShortsStore.open(path, secret);
    const created = first.createChannel({ name: "Science pilot", niche: "science", dailyTarget: 10 });
    if (!created.ok) throw new Error(created.reason);
    first.setConnection(created.channel.id, "connected", "UC-science-pilot");
    first.saveToken(created.channel.id, { accessToken: "access-token-value", refreshToken: refresh, expiry: "2026-12-03T00:00:00.000Z", scope: "youtube" });
    first.setSetting("worker_last_seen", "2026-12-03T12:00:00.000Z");
    first.setSetting("upload_armed", "false");
    const mirror = first.listTokenMirrors();
    first.saveOauthMirror(JSON.stringify(mirror));
    writeOauthBackup(dir, mirror);
    resetGeneratedWork(first, join(dir, "media"));
    expect(first.readToken(created.channel.id)?.refreshToken).toBe(refresh);
    expect(first.getChannel(created.channel.id)?.youtubeChannelId).toBe("UC-science-pilot");
    expect(first.getChannel(created.channel.id)?.dailyTarget).toBe(10);
    expect(JSON.stringify(first.readOauthMirror())).not.toContain(refresh);
    first.close();

    const restarted = ShortsStore.open(path, secret);
    expect(restarted.readToken(created.channel.id)?.refreshToken).toBe(refresh);
    expect(restarted.getChannel(created.channel.id)?.youtubeChannelId).toBe("UC-science-pilot");
    expect(restarted.uploadArmed()).toBe(false);
    restarted.close();

    process.env.SHORTS_DB_PATH = join(dir, "deployed.sqlite");
    process.env.TOKEN_SECRET = secret;
    process.env.WORKER_TOKEN = "desk-worker-token-ok";
    resetStoreForTests();
    const response = await heartbeat(new Request("https://shorts-desk.example/api/worker/heartbeat", {
      method: "POST",
      headers: { authorization: "Bearer desk-worker-token-ok", "content-type": "application/json" },
      body: JSON.stringify({ label: "windows-laptop", ffmpeg: true, espeak: true, oauthBackup: mirror, diskFreeBytes: 1024 ** 3, diskTotalBytes: 20 * 1024 ** 3 }),
    }));
    expect(response.status).toBe(200);
    const text = await response.text();
    expect(text).not.toContain(refresh);
    const hosted = getStore();
    const channel = hosted.listChannels()[0];
    expect(channel?.youtubeChannelId).toBe("UC-science-pilot");
    expect(hosted.readToken(channel?.id || "")?.refreshToken).toBe(refresh);
    expect(channel?.connectionStatus).toBe("connected");
    expect(hosted.uploadArmed()).toBe(false);
    hosted.setSetting("worker_last_seen", "2026-12-03T08:00:00.000Z");
    const offline = describeDailyRun(hosted, new Date("2026-12-03T12:00:00.000Z"));
    expect(offline.youtubeLabel).toBe("Connected");
    expect(offline.workerLabel).toBe("Offline");
    expect(offline.storageWarning).toMatch(/not changed/);
    hosted.setSetting("worker_last_seen", "2026-12-03T12:00:00.000Z");
    const running = describeDailyRun(hosted, new Date("2026-12-03T12:01:00.000Z"));
    expect(running.workerLabel).toBe("Running");
    expect(running.youtubeLabel).toBe("Connected");
    expect(hosted.getChannel(channel?.id || "")?.youtubeChannelId).toBe("UC-science-pilot");
  });

  it("refreshes an expired access token and does not treat a laptop outage as a revoked YouTube grant", async () => {
    const refreshed = await refreshGoogleAccess({
      accessToken: "old-access",
      refreshToken: refresh,
      expiry: "2026-12-03T00:00:00.000Z",
      clientId: "client",
      clientSecret: "secret",
      now: new Date("2026-12-03T02:00:00.000Z"),
      fetchImpl: async () => new Response(JSON.stringify({ access_token: "new-access", expires_in: 3600 }), { status: 200 }),
    });
    expect(refreshed.ok).toBe(true);
    if (refreshed.ok) {
      expect(refreshed.accessToken).toBe("new-access");
      expect(refreshed.refreshToken).toBe(refresh);
    }
    expect(youtubeRevoked("Request unauthorized")).toBe(false);
    expect(youtubeRevoked("invalid_grant")).toBe(true);
    const { store, channel } = openStore(3);
    store.setConnection(channel.id, "connected", "UC-science-pilot");
    store.saveToken(channel.id, { accessToken: "access-token-value", refreshToken: refresh, scope: "youtube" });
    store.insertVideo(sample(channel.id, "approved", "2026-11-30T02:00:00.000Z"));
    recordWorkerUpload(store, { videoId: "video-12345678", ok: false, error: "Request unauthorized" });
    expect(store.getChannel(channel.id)?.connectionStatus).toBe("connected");
    expect(store.readToken(channel.id)?.refreshToken).toBe(refresh);
    recordWorkerUpload(store, { videoId: "video-12345678", ok: false, error: "invalid_grant" });
    expect(store.getChannel(channel.id)?.connectionStatus).toBe("needs_setup");
    expect(store.readToken(channel.id)?.refreshToken).toBe(refresh);
    expect(describeDailyRun(store).youtubeLabel).toBe("Reauthorization required");
  });
});

function openStore(dailyTarget: number) {
  const dir = mkdtempSync(join(tmpdir(), "shorts-target-"));
  const store = ShortsStore.open(join(dir, "desk.sqlite"), secret);
  stores.push(store);
  const created = store.createChannel({ name: "Science pilot", niche: "science", dailyTarget });
  if (!created.ok) throw new Error(created.reason);
  return { store, channel: created.channel };
}

function sample(channelId: string, status: VideoRecord["status"], createdAt: string): VideoRecord {
  return {
    id: "video-12345678",
    channelId,
    title: "How a shadow gets longer",
    topic: "how a shadow gets longer when the light moves lower",
    angle: "mechanism",
    status,
    script: "A lower light means a longer shadow.",
    description: "A lower light means a longer shadow.",
    tags: [],
    brief: null,
    scenes: [],
    contentIdentity: `sample-${status}-${createdAt}`,
    quality: status === "approved" ? { passed: true, blockedPublish: false, summary: "Checks passed.", checks: [] } : null,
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
    createdAt,
    uploadedAt: null,
  };
}
