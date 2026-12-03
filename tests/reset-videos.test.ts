import { mkdtempSync, mkdirSync, readFileSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { POST as heartbeat } from "../src/app/api/worker/heartbeat/route";
import { ShortsStore } from "../src/lib/shorts/db";
import { LESSON_COUNT, startDailyRun } from "../src/lib/shorts/daily";
import { getStore, resetStoreForTests } from "../src/lib/shorts/runtime";
import { previewGeneratedWork, RESET_CONFIRMATION, resetGeneratedWork } from "../src/lib/shorts/reset-videos";
import type { VideoRecord } from "../src/lib/shorts/types";

const stores: ShortsStore[] = [];

afterEach(() => {
  while (stores.length) stores.pop()?.close();
  delete process.env.SHORTS_DB_PATH;
  delete process.env.TOKEN_SECRET;
  delete process.env.WORKER_TOKEN;
  resetStoreForTests();
});

describe("daily video target and reset", () => {
  it("saves 15, refuses 40 without lowering the saved target, and does not duplicate a full queue", () => {
    const { store, channel } = openStore();
    const saved = store.setDailyTarget(channel.id, 15);
    expect(saved.ok && saved.dailyTarget).toBe(15);
    const refused = store.setDailyTarget(channel.id, 40);
    expect(refused.ok).toBe(false);
    expect(store.getChannel(channel.id)?.dailyTarget).toBe(15);
    const now = new Date("2026-11-30T02:00:00.000Z");
    const first = startDailyRun(store, now);
    expect(first.ok && first.created).toBe(true);
    if (!first.ok) return;
    expect(first.message).toMatch(/stays 15/);
    expect(first.message).toMatch(/not reduced/);
    const jobs = store.topicsInBatch(first.batchId);
    expect(jobs).toHaveLength(LESSON_COUNT);
    expect(new Set(jobs.map((job) => job.topic)).size).toBe(LESSON_COUNT);
    const second = startDailyRun(store, now);
    expect(second.ok && second.created).toBe(false);
    expect(store.listTopics()).toHaveLength(LESSON_COUNT);
  });

  it("clears generated videos and jobs while keeping YouTube, the target, and the worker", () => {
    const root = mkdtempSync(join(tmpdir(), "shorts-reset-"));
    const media = join(root, "media");
    const folder = join(media, "video-12345678");
    mkdirSync(folder, { recursive: true });
    writeFileSync(join(folder, "video.mp4"), "video");
    writeFileSync(join(folder, "thumbnail.jpg"), "thumb");
    writeFileSync(join(folder, "captions.srt"), "1\n00:00:00,000 --> 00:00:01,000\nA high sun\n");
    writeFileSync(join(folder, "voice.json"), "{\"gender\":\"F\"}");
    const outside = join(root, "outside.mp4");
    writeFileSync(outside, "leave");
    const store = ShortsStore.open(join(root, "desk.sqlite"), "test-secret-value");
    stores.push(store);
    const created = store.createChannel({ name: "Everyday Why", niche: "science", dailyTarget: 3 });
    if (!created.ok) throw new Error(created.reason);
    store.setConnection(created.channel.id, "connected", "UC-everyday-why");
    store.saveToken(created.channel.id, { accessToken: "access-token-value", refreshToken: "refresh-token-value", expiry: "2026-12-03T00:00:00.000Z", scope: "youtube" });
    store.setDailyTarget(created.channel.id, 15);
    store.setSetting("upload_armed", "false");
    store.setSetting("worker_last_seen", "2026-12-03T16:00:00.000Z");
    store.setSetting("worker_label", "windows-laptop");
    store.addQuota("2026-12-04", 1600);
    store.addTopic({ channelId: created.channel.id, topic: "how a shadow gets longer when the light moves lower", sourceNotes: "everyday-why-auto:shadow" });
    store.insertVideo(video(created.channel.id, outside, join(folder, "thumbnail.jpg"), join(folder, "captions.srt")));
    const preview = previewGeneratedWork(store);
    expect(preview.videos).toBe(1);
    expect(preview.jobs).toBe(1);
    expect(preview.youtubeRecords).toBe(1);
    const report = resetGeneratedWork(store, media);
    expect(report.videos).toBe(1);
    expect(report.jobs).toBe(1);
    expect(report.filesDeleted).toBeGreaterThan(0);
    expect(report.filesFailed).toEqual([]);
    expect(report.filesLeftOnAnotherComputer).toBe(1);
    expect(report.youtubeRecordsCleared).toBe(1);
    expect(report.complete).toBe(false);
    expect(store.listVideos()).toEqual([]);
    expect(store.listTopics()).toEqual([]);
    expect(store.listQueue()).toEqual([]);
    expect(store.slotsUsed(created.channel.id, new Date("2026-12-04T02:00:00.000Z"))).toBe(0);
    expect(readFileSync(outside, "utf8")).toBe("leave");
    const channel = store.getChannel(created.channel.id);
    expect(channel?.youtubeChannelId).toBe("UC-everyday-why");
    expect(channel?.connectionStatus).toBe("connected");
    expect(channel?.dailyTarget).toBe(15);
    expect(store.readToken(created.channel.id)?.refreshToken).toBe("refresh-token-value");
    expect(store.uploadArmed()).toBe(false);
    expect(store.setting("worker_last_seen")).toBe("2026-12-03T16:00:00.000Z");
    expect(store.setting("worker_label")).toBe("windows-laptop");
    expect(store.quotaUsed("2026-12-04")).toBe(1600);
    expect(RESET_CONFIRMATION).toBe("RESET VIDEOS");
  });

  it("asks the registered worker to clear laptop copies and keeps the YouTube mirror", async () => {
    const root = mkdtempSync(join(tmpdir(), "shorts-reset-host-"));
    process.env.SHORTS_DB_PATH = join(root, "hosted.sqlite");
    process.env.TOKEN_SECRET = "test-secret-value";
    process.env.WORKER_TOKEN = "desk-worker-token-ok";
    resetStoreForTests();
    const store = getStore();
    const channel = store.listChannels()[0];
    if (!channel) throw new Error("The desk did not keep its pilot channel.");
    store.setDailyTarget(channel.id, 15);
    store.setConnection(channel.id, "connected", "UC-everyday-why");
    store.saveToken(channel.id, { accessToken: "access-token-value", refreshToken: "refresh-token-value", scope: "youtube" });
    store.setSetting("generation_reset_id", "reset-1");
    store.setSetting("generation_reset_acked", "");
    const pending = await heartbeat(new Request("https://shorts-desk.example/api/worker/heartbeat", {
      method: "POST",
      headers: { authorization: "Bearer desk-worker-token-ok", "content-type": "application/json" },
      body: JSON.stringify({ label: "windows-laptop", ffmpeg: true, espeak: true }),
    }));
    const pendingBody = (await pending.json()) as { resetGeneration: string | null; oauthMirror: Array<{ youtubeChannelId: string | null }> };
    expect(pendingBody.resetGeneration).toBe("reset-1");
    expect(pendingBody.oauthMirror[0]?.youtubeChannelId).toBe("UC-everyday-why");
    const acked = await heartbeat(new Request("https://shorts-desk.example/api/worker/heartbeat", {
      method: "POST",
      headers: { authorization: "Bearer desk-worker-token-ok", "content-type": "application/json" },
      body: JSON.stringify({ label: "windows-laptop", ffmpeg: true, espeak: true, resetAck: "reset-1", resetFailures: ["C:\\Users\\faisa\\Shorts-Desk\\data\\media\\locked.mp4: busy"] }),
    }));
    const ackedBody = (await acked.json()) as { resetGeneration: string | null };
    expect(ackedBody.resetGeneration).toBeNull();
    expect(store.setting("generation_reset_failures")).toContain("locked.mp4");
    expect(store.getChannel(channel.id)?.youtubeChannelId).toBe("UC-everyday-why");
    expect(store.readToken(channel.id)?.refreshToken).toBe("refresh-token-value");
    expect(store.getChannel(channel.id)?.dailyTarget).toBe(15);
    expect(store.setting("worker_label")).toBe("windows-laptop");
  });
});

function openStore() {
  const dir = mkdtempSync(join(tmpdir(), "shorts-target-"));
  const store = ShortsStore.open(join(dir, "desk.sqlite"), "test-secret-value");
  stores.push(store);
  const created = store.createChannel({ name: "Everyday Why", niche: "science", dailyTarget: 3 });
  if (!created.ok) throw new Error(created.reason);
  return { store, channel: created.channel };
}

function video(channelId: string, filePath: string, thumbnailPath: string, captionsPath: string): VideoRecord {
  return {
    id: "video-12345678",
    channelId,
    title: "How a shadow gets longer",
    topic: "how a shadow gets longer when the light moves lower",
    angle: "mechanism",
    status: "published",
    script: "A lower light means a longer shadow.",
    description: "A lower light means a longer shadow.",
    tags: [],
    brief: null,
    scenes: [],
    contentIdentity: "reset-video",
    quality: null,
    error: null,
    filePath,
    thumbnailPath,
    captionsPath,
    youtubeVideoId: "yt-shadow",
    youtubeUrl: "https://www.youtube.com/shorts/yt-shadow",
    durationSec: 27,
    width: 1080,
    height: 1920,
    disclosure: "AI",
    createdAt: "2026-12-03T18:00:00.000Z",
    uploadedAt: "2026-12-03T18:10:00.000Z",
  };
}
