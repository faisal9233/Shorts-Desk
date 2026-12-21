import { mkdtempSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { pollDesk } from "../src/lib/shorts/desk-poll";
import { ShortsStore } from "../src/lib/shorts/db";
import { oauthSetup } from "../src/lib/shorts/oauth";
import { publishingDecision } from "../src/lib/shorts/publish";
import { signSession, verifySession } from "../src/lib/shorts/session";
import type { TopicJob } from "../src/lib/shorts/types";
import { acceptWorkerResult, deploymentHealth, queueRemoteJob, workerAuthorized, workerLink } from "../src/lib/shorts/worker-link";

const stores: ShortsStore[] = [];

function openStore() {
  const dir = mkdtempSync(join(tmpdir(), "shorts-deploy-"));
  const store = ShortsStore.open(join(dir, "desk.sqlite"), "test-secret-value");
  stores.push(store);
  const created = store.createChannel({ name: "Pilot explainers", niche: "careful explanations", dailyTarget: 3 });
  if (!created.ok) throw new Error(created.reason);
  return { store, dir, channel: created.channel };
}

afterEach(() => {
  while (stores.length) stores.pop()?.close();
});

describe("dashboard session", () => {
  it("accepts a signed session and rejects a different secret", () => {
    const token = signSession("a-long-test-secret", 1_000);
    expect(verifySession(token, "a-long-test-secret", 1_000)).toBe(true);
    expect(verifySession(token, "another-long-secret", 1_000)).toBe(false);
    expect(verifySession(token, "a-long-test-secret", 1_000 + 13 * 60 * 60 * 1000)).toBe(false);
  });
});

describe("worker connection", () => {
  it("reports the laptop offline until a recent heartbeat", () => {
    const now = Date.parse("2026-11-28T02:00:00.000Z");
    expect(workerLink(null, now).state).toBe("offline");
    expect(workerLink(new Date(now - 30_000).toISOString(), now).state).toBe("online");
    expect(workerLink(new Date(now - 10 * 60_000).toISOString(), now).state).toBe("offline");
  });

  it("rejects a missing or short worker token", () => {
    expect(workerAuthorized("Bearer desk-worker-token-ok", "desk-worker-token-ok")).toBe(true);
    expect(workerAuthorized("Bearer desk-worker-token-ok", "\"desk-worker-token-ok\"\n")).toBe(true);
    expect(workerAuthorized("Bearer WORKER_TOKEN=desk-worker-token-ok", "desk-worker-token-ok")).toBe(true);
    expect(workerAuthorized("bearer desk-worker-token-ok", "desk-worker-token-ok")).toBe(true);
    expect(workerAuthorized("Bearer wrong-token-value", "desk-worker-token-ok")).toBe(false);
    expect(workerAuthorized("Bearer dashboard-token-value", "desk-worker-token-ok")).toBe(false);
    expect(workerAuthorized(null, "short")).toBe(false);
  });

  it("queues a hosted job without rendering and keeps a second claim from taking it", () => {
    const { store, channel } = openStore();
    const queued = queueRemoteJob(store, {
      channelId: channel.id,
      topic: "Why a kettle lid ticks before a full boil",
      sourceNotes: "The lid clicks once while the water is still only shimmering, then goes quiet.",
    });
    expect(queued.ok).toBe(true);
    expect(store.listVideos()).toHaveLength(0);
    const first = store.claimNextTopic(new Date("2026-11-28T02:00:00.000Z"));
    const second = store.claimNextTopic(new Date("2026-11-28T02:00:10.000Z"));
    expect(first?.status).toBe("claimed");
    expect(second).toBeNull();
  });

  it("returns a stale claim to the queue", () => {
    const { store, channel } = openStore();
    queueRemoteJob(store, { channelId: channel.id, topic: "Lid tick", sourceNotes: "A single click before the boil, heard at the handle." });
    const claimed = store.claimNextTopic(new Date("2026-11-28T02:00:00.000Z"));
    const again = store.claimNextTopic(new Date("2026-11-28T02:21:00.000Z"));
    expect(again?.id).toBe(claimed?.id);
    expect(again?.status).toBe("claimed");
  });

  it("stores a passed render in the queue and does not mark it uploaded", () => {
    const { store, dir, channel } = openStore();
    const queued = queueRemoteJob(store, { channelId: channel.id, topic: "Lid tick", sourceNotes: "A single click before the boil, heard at the handle." });
    if (!queued.ok) throw new Error(queued.message);
    store.claimNextTopic();
    const saved = acceptWorkerResult(store, join(dir, "media"), {
      jobId: queued.jobId,
      ok: true,
      message: "Rendered on the laptop.",
      videoId: "video-from-laptop",
      title: "Why the lid ticks",
      quality: { passed: true, blockedPublish: false, summary: "Checks passed.", checks: [] },
      thumbnailBase64: Buffer.from("thumb").toString("base64"),
    });
    expect(saved.ok).toBe(true);
    const video = store.getVideo("video-from-laptop");
    expect(video?.status).toBe("approved");
    expect(video?.youtubeVideoId).toBeNull();
    expect(store.queueFor("video-from-laptop")?.state).toBe("waiting_publish");
    expect(video?.thumbnailPath).toBeTruthy();
    expect(store.topic(queued.jobId)?.resultVideoId).toBe("video-from-laptop");
  });

  it("polls one job and posts the result", async () => {
    const calls: string[] = [];
    const job: TopicJob = {
      id: "job-12345678",
      channelId: "channel",
      topic: "Lid tick",
      sourceNotes: "A single click before the boil.",
      angle: null,
      status: "claimed",
      createdAt: "2026-11-28T02:00:00.000Z",
      claimedAt: "2026-11-28T02:00:00.000Z",
      resultVideoId: null,
      batchId: null,
    };
    const result = await pollDesk({
      deskUrl: "https://desk.example",
      token: "desk-worker-token-ok",
      renderJob: async () => ({ ok: true, message: "Rendered on the laptop.", videoId: "video-from-laptop" }),
      fetchImpl: (async (url: string | URL, init?: RequestInit) => {
        calls.push(`${init?.method || "GET"} ${url}`);
        if (String(url).endsWith("/jobs")) return new Response(JSON.stringify({ jobs: [job] }), { status: 200 });
        return new Response(JSON.stringify({ ok: true }), { status: 200 });
      }) as typeof fetch,
    });
    expect(result.ok).toBe(true);
    expect(calls.map((call) => call.split(" ")[0])).toEqual(["POST", "GET", "POST"]);
  });
});

describe("oauth and publishing gate", () => {
  it("does not ask for a Google password when OAuth is incomplete", () => {
    const setup = oauthSetup({});
    expect(setup.ready).toBe(false);
    expect(setup.passwordRequested).toBe(false);
    expect(setup.missing).toContain("GOOGLE_OAUTH_CLIENT_SECRET");
  });

  it("keeps an upload locked until the gate is armed", () => {
    const decision = publishingDecision({
      qualityPassed: true,
      oauthConnected: true,
      uploadArmed: false,
      quotaUsed: 0,
      publishedToday: 0,
      dailyTarget: 3,
      channelActive: true,
      fileReady: true,
    });
    expect(decision.allow).toBe(false);
  });
});

describe("deployment health", () => {
  it("names local SQLite when the desk is not in dashboard mode", () => {
    const health = deploymentHealth();
    expect(health.persistence).toBe("local-sqlite");
    expect(health.autoDeploy).toBe("commit");
    expect(health.url).toBeNull();
  });
});
