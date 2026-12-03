import { mkdtempSync, rmSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { GET as dailyGet, POST as dailyPost } from "../src/app/api/daily/route";
import { POST as produce } from "../src/app/api/produce/route";
import { GET as productionGet } from "../src/app/api/production/[id]/route";
import { GET as workerJobs } from "../src/app/api/worker/jobs/route";
import { POST as workerResult } from "../src/app/api/worker/result/route";
import { getStore, resetStoreForTests } from "../src/lib/shorts/runtime";
import { signSession, SESSION_COOKIE } from "../src/lib/shorts/session";
import type { VideoRecord } from "../src/lib/shorts/types";

const secret = "generation-cap-secret";
const dashboard = "dashboard-token-value";
const worker = "desk-worker-token-ok";
const blocked = "The pilot channel already used 3 of 3 Shorts for this Singapore day.";
const dirs: string[] = [];

function tempDir() {
  const dir = mkdtempSync(join(tmpdir(), "shorts-cap-"));
  dirs.push(dir);
  return dir;
}

function deskRequest(url: string, init: RequestInit = {}) {
  const headers = new Headers(init.headers);
  headers.set("cookie", `${SESSION_COOKIE}=${signSession(secret)}`);
  headers.set("x-shorts-desk", "1");
  return new Request(url, { ...init, headers });
}

afterEach(() => {
  resetStoreForTests();
  delete process.env.SHORTS_DB_PATH;
  delete process.env.SHORTS_MEDIA_DIR;
  delete process.env.TOKEN_SECRET;
  delete process.env.DASHBOARD_TOKEN;
  delete process.env.WORKER_TOKEN;
  delete process.env.SHORTS_RUNTIME;
  while (dirs.length) rmSync(dirs.pop() || "", { recursive: true, force: true });
});

describe("live generation API", () => {
  it("queues more than 10 jobs after 3 Shorts already exist and retries a saved 3-of-3 failure", async () => {
    const dir = tempDir();
    process.env.SHORTS_DB_PATH = join(dir, "desk.sqlite");
    process.env.SHORTS_MEDIA_DIR = join(dir, "media");
    process.env.TOKEN_SECRET = secret;
    process.env.DASHBOARD_TOKEN = dashboard;
    process.env.WORKER_TOKEN = worker;
    process.env.SHORTS_RUNTIME = "dashboard";
    resetStoreForTests();
    const store = getStore();
    const channel = store.listChannels()[0];
    if (!channel) throw new Error("The pilot channel was not created.");
    expect(channel.dailyTarget).toBe(3);
    const now = new Date().toISOString();
    for (let index = 0; index < 3; index += 1) {
      store.insertVideo(video(channel.id, `video-kept-${index}`, `why kept lesson ${index} already exists`, "approved", null, now));
    }
    expect(store.slotsUsed(channel.id)).toBe(3);
    expect(store.uploadArmed()).toBe(false);

    const jobIds: string[] = [];
    for (let index = 0; index < 12; index += 1) {
      const response = await produce(
        deskRequest("https://shorts-desk.example/api/produce", {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ topic: `why fresh lesson ${index + 1} can still be queued` }),
        }),
      );
      const text = await response.text();
      expect(response.status, text).toBe(200);
      expect(text).not.toContain("already used");
      expect(text).not.toContain("3 of 3");
      const body = JSON.parse(text) as { ok: boolean; jobId?: string };
      expect(body.ok).toBe(true);
      if (body.jobId) jobIds.push(body.jobId);
    }
    expect(jobIds).toHaveLength(12);
    expect(store.uploadArmed()).toBe(false);

    const claimed: string[] = [];
    for (let index = 0; index < 12; index += 1) {
      const response = await workerJobs(new Request("https://shorts-desk.example/api/worker/jobs", { headers: { authorization: `Bearer ${worker}` } }));
      const text = await response.text();
      expect(text).not.toContain("already used");
      expect(text).not.toContain("3 of 3");
      const body = JSON.parse(text) as { jobs: Array<{ id: string }> };
      expect(body.jobs).toHaveLength(1);
      claimed.push(body.jobs[0].id);
    }
    expect(new Set(claimed)).toEqual(new Set(jobIds));

    const extra = await produce(
      deskRequest("https://shorts-desk.example/api/produce", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ topic: "why one more lesson is still accepted" }),
      }),
    );
    const extraBody = JSON.parse(await extra.text()) as { jobId: string };
    const claimedExtra = await workerJobs(new Request("https://shorts-desk.example/api/worker/jobs", { headers: { authorization: `Bearer ${worker}` } }));
    const extraJob = (JSON.parse(await claimedExtra.text()) as { jobs: Array<{ id: string }> }).jobs[0];
    expect(extraJob.id).toBe(extraBody.jobId);
    const rejected = await workerResult(
      new Request("https://shorts-desk.example/api/worker/result", {
        method: "POST",
        headers: { authorization: `Bearer ${worker}`, "content-type": "application/json" },
        body: JSON.stringify({ jobId: extraJob.id, ok: false, message: blocked }),
      }),
    );
    const rejectedText = await rejected.text();
    expect(rejected.status).toBe(200);
    expect(rejectedText).not.toContain("already used");
    expect(rejectedText).not.toContain("3 of 3");
    const again = await workerJobs(new Request("https://shorts-desk.example/api/worker/jobs", { headers: { authorization: `Bearer ${worker}` } }));
    const retried = JSON.parse(await again.text()) as { jobs: Array<{ id: string }> };
    expect(retried.jobs[0]?.id).toBe(extraJob.id);

    const saved = video(channel.id, "video-blocked-3", "why a saved quota failure can be retried", "failed", blocked, now);
    store.insertVideo(saved);
    const stuck = store.addTopic({ channelId: channel.id, topic: saved.topic, sourceNotes: "A saved failure from the old daily count." });
    store.attachTopicResult(stuck, saved.id);
    store.finishTopic(stuck, "failed");
    const before = store.listVideos().length;
    const dashboardResponse = await dailyGet(deskRequest("https://shorts-desk.example/api/daily"));
    const dashboardText = await dashboardResponse.text();
    expect(dashboardText).not.toContain("already used");
    expect(dashboardText).not.toContain("3 of 3");
    expect(store.getVideo(saved.id)?.id).toBe(saved.id);
    expect(store.getVideo(saved.id)?.status).toBe("draft");
    expect(store.getVideo(saved.id)?.error).toBeNull();
    expect(store.topic(stuck)?.status).toBe("pending");
    expect(store.listVideos()).toHaveLength(before);
    const status = await productionGet(deskRequest("https://shorts-desk.example/api/production/stuck"), { params: Promise.resolve({ id: stuck }) });
    const statusText = await status.text();
    expect(statusText).not.toContain("already used");
    expect(statusText).not.toContain("3 of 3");
    const started = await dailyPost(deskRequest("https://shorts-desk.example/api/daily", { method: "POST" }));
    const startedText = await started.text();
    expect(startedText).not.toContain("already used");
    expect(startedText).not.toContain("3 of 3");
    expect(store.uploadArmed()).toBe(false);
  });
});

function video(channelId: string, id: string, topic: string, status: VideoRecord["status"], error: string | null, createdAt: string): VideoRecord {
  return {
    id,
    channelId,
    title: topic,
    topic,
    angle: "mechanism",
    status,
    script: "A plain explanation of the lesson.",
    description: "A plain explanation of the lesson.",
    tags: [],
    brief: null,
    scenes: [],
    contentIdentity: id,
    quality: null,
    error,
    filePath: null,
    thumbnailPath: null,
    captionsPath: null,
    youtubeVideoId: null,
    youtubeUrl: null,
    durationSec: null,
    width: null,
    height: null,
    disclosure: "AI",
    createdAt,
    uploadedAt: null,
  };
}
