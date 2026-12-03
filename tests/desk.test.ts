import { mkdtempSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { planActivation, planChannel, slotsUsed } from "../src/lib/shorts/channels";
import { decryptSecret, encryptSecret } from "../src/lib/shorts/crypto";
import { ShortsStore } from "../src/lib/shorts/db";
import { passingProbe } from "../src/lib/shorts/engine";
import { oauthSetup, youtubeAuthUrl } from "../src/lib/shorts/oauth";
import { advancePublishing, produceShort, type MediaEngine } from "../src/lib/shorts/pipeline";
import { queueRemoteJob } from "../src/lib/shorts/worker-link";
import { recordWorkerUpload } from "../src/lib/shorts/worker-publish";
import { sgtDayKey } from "../src/lib/shorts/time";
import { publishingDecision } from "../src/lib/shorts/publish";
import { runQualityChecks } from "../src/lib/shorts/quality";
import { buildReport } from "../src/lib/shorts/reports";
import { composeScript } from "../src/lib/shorts/script";
import { summarize } from "../src/lib/shorts/stats";
import { assertTransition } from "../src/lib/shorts/transitions";
import type { Channel } from "../src/lib/shorts/types";
import { AI_DISCLOSURE } from "../src/lib/shorts/types";

const stores: ShortsStore[] = [];

function openStore() {
  const dir = mkdtempSync(join(tmpdir(), "shorts-"));
  const store = ShortsStore.open(join(dir, "desk.sqlite"), "test-secret");
  stores.push(store);
  return { store, dir };
}

afterEach(() => {
  while (stores.length) stores.pop()?.close();
});

const note = "Steam lifts the loose lid a moment before the water looks violent in the glass kettle.";

function engine(probe = passingProbe()): MediaEngine {
  return {
    async render(_spec, outDir) {
      return {
        ok: true,
        videoPath: join(outDir, "video.mp4"),
        thumbnailPath: join(outDir, "thumbnail.jpg"),
        captionsPath: join(outDir, "captions.srt"),
        probe,
        tools: ["fake-renderer"],
        voice: { id: "en-us+female2", name: "female2", gender: "F", language: "en-us" },
        assets: [
          {
            kind: "generated",
            license: "original-generated",
            commercialUse: true,
            source: "FFmpeg frames drawn on this computer. No stock clips and no music bed.",
          },
        ],
      };
    },
  };
}

describe("channels", () => {
  it("keeps a single pilot and refuses a second active channel", () => {
    const first = planChannel([], { name: "Pilot explainers", niche: "careful explanations" }, "2026-11-28T00:00:00.000Z", "a");
    const second = planChannel(first.ok ? [first.channel] : [], { name: "Standby kitchen", niche: "home kitchens" }, "2026-11-28T00:00:00.000Z", "b");
    expect(first.ok && first.channel.activation).toBe("pilot");
    expect(second.ok && second.channel.activation).toBe("standby");
    const channels = [first, second].flatMap((item) => (item.ok ? [item.channel] : []));
    const blocked = planActivation(channels, "b", false);
    expect(blocked.ok).toBe(false);
    const replaced = planActivation(channels, "b", true);
    expect(replaced.ok && replaced.demoteIds).toEqual(["a"]);
  });

  it("stops at 10 channels", () => {
    const existing: Channel[] = Array.from({ length: 10 }, (_, index) => ({
      id: String(index),
      name: `Channel ${index}`,
      youtubeChannelId: null,
      niche: "niche",
      connectionStatus: "not_connected",
      dailyTarget: 3,
      activation: index === 0 ? "pilot" : "standby",
      agentStatus: "idle",
      subscriberCount: null,
      totalViews: null,
      viewsSource: "none",
      revenueMicros: null,
      revenueSource: "none",
      createdAt: "2026-11-28T00:00:00.000Z",
    }));
    const extra = planChannel(existing, { name: "Eleventh", niche: "extra" }, "2026-11-28T00:00:00.000Z", "x");
    expect(extra.ok).toBe(false);
  });

  it("does not count failed videos against the daily slot", () => {
    const used = slotsUsed(
      [
        { channelId: "a", status: "approved", createdAt: "2026-11-28T02:00:00.000Z" },
        { channelId: "a", status: "failed", createdAt: "2026-11-28T03:00:00.000Z" },
        { channelId: "a", status: "paused", createdAt: "2026-11-28T04:00:00.000Z" },
        { channelId: "a", status: "draft", createdAt: "2026-11-28T05:00:00.000Z" },
      ],
      "a",
      Date.parse("2026-11-27T16:00:00.000Z"),
    );
    expect(used).toBe(1);
  });

  it("keeps the default target at 3 and allows a higher saved target", () => {
    const created = planChannel([], { name: "Everyday Why", niche: "science" }, "2026-11-28T00:00:00.000Z", "pilot");
    expect(created.ok && created.channel.dailyTarget).toBe(3);
    const raised = planChannel([], { name: "Everyday Why", niche: "science", dailyTarget: 6 }, "2026-11-28T00:00:00.000Z", "pilot");
    expect(raised.ok && raised.channel.dailyTarget).toBe(6);
    const fifteen = planChannel([], { name: "Everyday Why", niche: "science", dailyTarget: 15 }, "2026-11-28T00:00:00.000Z", "pilot");
    expect(fifteen.ok && fifteen.channel.dailyTarget).toBe(15);
    const uncapped = planChannel([], { name: "Everyday Why", niche: "science", dailyTarget: 40 }, "2026-11-28T00:00:00.000Z", "pilot");
    expect(uncapped.ok && uncapped.channel.dailyTarget).toBe(40);
  });
});

describe("scripts and quality", () => {
  it("rejects thin notes, prohibited topics, and clickbait", () => {
    expect(composeScript({ topic: "kettles", niche: "home", sourceNotes: note }).ok).toBe(false);
    expect(composeScript({ topic: "how a kettle lid rattles", niche: "home", sourceNotes: "too short" }).ok).toBe(false);
    expect(composeScript({ topic: "how a child porn ring works", niche: "home", sourceNotes: note }).ok).toBe(false);
    expect(composeScript({ topic: "you won't believe this kettle trick", niche: "home", sourceNotes: note }).ok).toBe(false);
  });

  it("builds an original script from the owner note and discloses AI", () => {
    const composed = composeScript({ topic: "why a kettle lid rattles", niche: "home kitchens", sourceNotes: note, angle: "mechanism" });
    expect(composed.ok).toBe(true);
    if (!composed.ok) return;
    expect(composed.narration.toLowerCase()).toContain("steam");
    expect(composed.narration.toLowerCase()).toContain("lid");
    expect(composed.narration).not.toContain(note);
    expect(composed.narration).not.toContain("Walk through");
    expect(composed.narration).not.toContain("Leave out any number");
    expect(composed.description).toContain(AI_DISCLOSURE);
    expect(composed.narration).not.toMatch(/\d/);
    expect(new Set(composed.scenes.map((scene) => `${scene.visual}:${scene.stage}`)).size).toBeGreaterThanOrEqual(4);
  });

  it("blocks publishing when the picture is the wrong shape", () => {
    const report = runQualityChecks({
      probe: passingProbe({ width: 1920, height: 1080 }),
      narration: "A careful note about kettles and the steam under the lid.",
      title: "How to examine kettle lids",
      description: AI_DISCLOSURE,
      disclosure: AI_DISCLOSURE,
      assets: [{ kind: "generated", license: "original-generated", commercialUse: true, source: "local" }],
      duplicate: false,
      repetitive: false,
      scriptAccepted: true,
      hasMusic: false,
    });
    expect(report.passed).toBe(false);
    expect(report.blockedPublish).toBe(true);
    expect(report.checks.find((item) => item.id === "aspect_ratio")?.passed).toBe(false);
  });

  it("does not pass a male voice or a missing voice", () => {
    const base = {
      probe: passingProbe(),
      narration: "A careful note about kettles and the steam under the lid.",
      title: "Why a kettle lid rattles",
      description: AI_DISCLOSURE,
      disclosure: AI_DISCLOSURE,
      assets: [{ kind: "generated" as const, license: "original-generated" as const, commercialUse: true as const, source: "local" }],
      duplicate: false,
      repetitive: false,
      scriptAccepted: true,
      hasMusic: false,
      scenes: [
        { kicker: "light", heading: "A high sun", body: "A high sun", narration: "The sun is high.", visual: "shadow", stage: 0 },
        { kicker: "light", heading: "A short shadow", body: "A short shadow", narration: "The shadow is short.", visual: "shadow", stage: 1 },
        { kicker: "light", heading: "The sun drops", body: "The sun drops", narration: "The sun moves lower.", visual: "shadow", stage: 2 },
        { kicker: "light", heading: "The shadow stretches", body: "The shadow stretches", narration: "The shadow grows longer.", visual: "shadow", stage: 3 },
      ],
    };
    const male = runQualityChecks({ ...base, voice: { id: "en-us", name: "English_(America)", gender: "M", language: "en-us" } });
    expect(male.passed).toBe(false);
    expect(male.checks.find((item) => item.id === "female_voice")?.passed).toBe(false);
    const missing = runQualityChecks({ ...base, voice: null });
    expect(missing.passed).toBe(false);
    expect(missing.checks.find((item) => item.id === "female_voice")?.passed).toBe(false);
    const female = runQualityChecks({ ...base, voice: { id: "en-us+female2", name: "female2", gender: "F", language: "en-us" } });
    expect(female.checks.find((item) => item.id === "female_voice")?.passed).toBe(true);
    expect(female.passed).toBe(true);
    const leaked = runQualityChecks({ ...base, narration: "Walk through one plain explanation, then stop. Leave out any number or name." });
    expect(leaked.checks.find((item) => item.id === "audience_script")?.passed).toBe(false);
    expect(leaked.passed).toBe(false);
    const card = runQualityChecks({ ...base, scenes: base.scenes.map((scene) => ({ ...scene, visual: "card", stage: 0 })) });
    expect(card.checks.find((item) => item.id === "topic_visuals")?.passed).toBe(false);
    expect(card.passed).toBe(false);
  });
});

describe("publishing queue", () => {
  it("refuses an upload without OAuth, without the arm switch, and when quota is gone", () => {
    expect(publishingDecision({
      qualityPassed: true,
      oauthConnected: false,
      uploadArmed: true,
      quotaUsed: 0,
      publishedToday: 0,
      dailyTarget: 3,
      channelActive: true,
      fileReady: true,
    }).allow).toBe(false);
    expect(publishingDecision({
      qualityPassed: true,
      oauthConnected: true,
      uploadArmed: false,
      quotaUsed: 0,
      publishedToday: 0,
      dailyTarget: 3,
      channelActive: true,
      fileReady: true,
    }).allow).toBe(false);
    const quota = publishingDecision({
      qualityPassed: true,
      oauthConnected: true,
      uploadArmed: true,
      quotaUsed: 9000,
      publishedToday: 0,
      dailyTarget: 3,
      channelActive: true,
      fileReady: true,
    });
    expect(quota.allow).toBe(false);
    if (!quota.allow) expect(quota.reason).toMatch(/quota/i);
    const generationIsSeparate = publishingDecision({
      qualityPassed: true,
      oauthConnected: true,
      uploadArmed: true,
      quotaUsed: 0,
      publishedToday: 15,
      dailyTarget: 3,
      channelActive: true,
      fileReady: true,
    });
    expect(generationIsSeparate.allow).toBe(true);
  });

  it("does not call the uploader while uploads are locked", async () => {
    const { store, dir } = openStore();
    const created = store.createChannel({ name: "Pilot explainers", niche: "careful explanations" });
    expect(created.ok).toBe(true);
    if (!created.ok) return;
    const produced = await produceShort(
      store,
      { channelId: created.channel.id, topic: "why a kettle lid rattles", sourceNotes: note, angle: "mechanism", outDir: dir },
      engine(),
      new Date("2026-11-28T02:00:00.000Z"),
    );
    expect(produced.ok).toBe(true);
    if (!produced.ok) return;
    let calls = 0;
    const gated = await advancePublishing(store, produced.videoId, async () => {
      calls += 1;
      return { ok: true, videoId: "should-not-happen", url: "https://www.youtube.com/shorts/should-not-happen" };
    });
    expect(gated.ok).toBe(false);
    expect(calls).toBe(0);
    expect(store.getVideo(produced.videoId)?.status).toBe("paused");
    expect(store.getVideo(produced.videoId)?.youtubeVideoId).toBeNull();
    expect(store.queueFor(produced.videoId)?.state).toBe("waiting_publish");
  });

  it("keeps a failed quality check out of the uploader", async () => {
    const { store, dir } = openStore();
    const created = store.createChannel({ name: "Pilot explainers", niche: "careful explanations" });
    if (!created.ok) return;
    const produced = await produceShort(
      store,
      { channelId: created.channel.id, topic: "why a kettle lid rattles", sourceNotes: note, angle: "limitation", outDir: dir },
      engine(passingProbe({ width: 640, height: 360, durationSec: 4 })),
      new Date("2026-11-28T02:00:00.000Z"),
    );
    expect(produced.ok).toBe(false);
    const video = store.getVideo(produced.videoId || "");
    expect(video?.status).toBe("failed");
    expect(store.queueFor(video?.id || "")?.state).toBe("blocked");
    let calls = 0;
    await advancePublishing(store, video!.id, async () => {
      calls += 1;
      return { ok: false, error: "should not run", quota: false };
    });
    expect(calls).toBe(0);
  });
});

describe("reports and statistics", () => {
  it("does not invent views or revenue", () => {
    const now = new Date("2026-11-28T04:00:00.000Z");
    const channel: Channel = {
      id: "a",
      name: "Pilot",
      youtubeChannelId: null,
      niche: "notes",
      connectionStatus: "not_connected",
      dailyTarget: 3,
      activation: "pilot",
      agentStatus: "idle",
      subscriberCount: null,
      totalViews: 999,
      viewsSource: "none",
      revenueMicros: 500,
      revenueSource: "none",
      createdAt: now.toISOString(),
    };
    const stats = summarize({ channels: [channel], videos: [], queue: [], now });
    expect(stats.totalViews).toBeNull();
    expect(stats.estimatedRevenue).toBeNull();
    expect(stats.revenueLabel).toMatch(/official YouTube API/);
  });

  it("counts agent failures separately from uploads", () => {
    const now = new Date("2026-11-28T04:00:00.000Z");
    const report = buildReport({
      now,
      range: "day",
      videos: [],
      tasks: [
        {
          id: "1",
          agent: "quality",
          task: "Run policy and file checks",
          channelId: "a",
          videoId: "v",
          startedAt: now.toISOString(),
          completedAt: now.toISOString(),
          tools: [],
          success: false,
          error: "duration",
          nextAction: "recheck",
        },
        {
          id: "2",
          agent: "publishing",
          task: "Hold for publishing",
          channelId: "a",
          videoId: "v",
          startedAt: now.toISOString(),
          completedAt: now.toISOString(),
          tools: ["queue"],
          success: true,
          error: null,
          nextAction: "wait",
        },
      ],
    });
    const quality = report.rollups.find((item) => item.agent === "quality");
    const publishing = report.rollups.find((item) => item.agent === "publishing");
    expect(quality?.failed).toBe(1);
    expect(quality?.checked).toBe(1);
    expect(publishing?.uploaded).toBe(0);
  });
});

describe("status transitions and oauth", () => {
  it("rejects a jump from draft to published", () => {
    expect(() => assertTransition("draft", "published")).toThrow(/Cannot move/);
  });

  it("stores tokens encrypted and builds an OAuth URL without a password", () => {
    const payload = encryptSecret(JSON.stringify({ accessToken: "ya29.example" }), "test-secret");
    expect(payload).not.toContain("ya29.example");
    expect(decryptSecret(payload, "test-secret")).toContain("ya29.example");
    const url = youtubeAuthUrl({ clientId: "client", redirectUri: "http://127.0.0.1:4721/api/youtube/oauth/callback", state: "abc" });
    expect(url).toContain("accounts.google.com");
    expect(url.toLowerCase()).not.toContain("password");
    expect(oauthSetup({}).ready).toBe(false);
    expect(oauthSetup({}).passwordRequested).toBe(false);
  });
});

describe("pipeline slots", () => {
  it("does not block the 4th, 5th, 10th, or a later Short on the same Singapore day", async () => {
    const { store, dir } = openStore();
    const created = store.createChannel({ name: "Pilot explainers", niche: "careful explanations" });
    if (!created.ok) return;
    const now = new Date("2026-11-28T02:00:00.000Z");
    const topics = [
      "why a kettle lid rattles before the water boils",
      "why a metal spoon feels colder than a wooden one",
      "why a cold glass fogs on the outside of a warm room",
      "how a loose window rattles when the wind changes",
      "how a shadow gets longer when the light moves lower",
      "why a wet road shines after the rain",
      "how a bicycle pump warms the air it compresses",
      "why the sky scatters blue sunlight",
      "why ice floats on a pond",
      "why a mirror shows a reflection",
      "why thunder follows lightning",
    ];
    const results = [];
    for (const [index, topic] of topics.entries()) {
      const result = await produceShort(
        store,
        {
          channelId: created.channel.id,
          topic,
          sourceNotes: `Observation ${index} stays in the notes and is not spoken: steam, metal, glass, a window, and a shadow are separate lessons.`,
          angle: "worked_example",
          outDir: dir,
        },
        engine(),
        now,
      );
      results.push(result);
      expect(result.ok, result.message).toBe(true);
      expect(result.message).not.toMatch(/target of|daily limit|already used/i);
    }
    expect(results[3]?.ok).toBe(true);
    expect(results[4]?.ok).toBe(true);
    expect(results[9]?.ok).toBe(true);
    expect(results[10]?.ok).toBe(true);
    expect(store.listVideos().filter((video) => video.channelId === created.channel.id)).toHaveLength(11);
    expect(store.uploadArmed()).toBe(false);
    const queuedIds: string[] = [];
    for (let count = 0; count < 10; count += 1) {
      const queued = queueRemoteJob(store, {
        channelId: created.channel.id,
        topic: `why breath fogs on a cold morning ${count + 1}`,
        sourceNotes: note,
      });
      expect(queued.ok, queued.message).toBe(true);
      if (queued.ok) queuedIds.push(queued.jobId);
    }
    expect(new Set(queuedIds).size).toBe(10);
  });

  it("lets a higher daily target through and resets the count at Singapore midnight", async () => {
    const { store, dir } = openStore();
    const created = store.createChannel({ name: "Pilot explainers", niche: "careful explanations" });
    if (!created.ok) return;
    store.setConnection(created.channel.id, "connected", "UC-everyday-why");
    const saved = store.setDailyTarget(created.channel.id, 4);
    expect(saved.ok && saved.dailyTarget).toBe(4);
    expect(store.getChannel(created.channel.id)?.youtubeChannelId).toBe("UC-everyday-why");
    expect(store.uploadArmed()).toBe(false);
    const now = new Date("2026-11-28T02:00:00.000Z");
    const samples = [
      { topic: "why a cold glass fogs on the outside", sourceNotes: "The outside of the glass turned cloudy while the drink inside stayed clear." },
      { topic: "why a metal spoon feels colder than wood", sourceNotes: "The spoon and the table were in the same room, but the spoon felt colder to the hand." },
      { topic: "why a shadow grows when the lamp drops", sourceNotes: "Moving the lamp lower made the shadow of the cup reach farther across the table." },
      { topic: "why a wet road shines after the rain", sourceNotes: "The road still reflected the street light after the rain had stopped falling." },
    ];
    for (const sample of samples) {
      const result = await produceShort(
        store,
        { channelId: created.channel.id, topic: sample.topic, sourceNotes: sample.sourceNotes, outDir: dir },
        engine(),
        now,
      );
      expect(result.ok, result.message).toBe(true);
    }
    const afterMidnight = new Date("2026-11-28T16:30:00.000Z");
    expect(store.slotsUsed(created.channel.id, afterMidnight)).toBe(0);
    expect(store.publishedToday(created.channel.id, afterMidnight)).toBe(0);
    const next = await produceShort(
      store,
      { channelId: created.channel.id, topic: "why ice floats on a pond", sourceNotes: note, outDir: dir },
      engine(),
      afterMidnight,
    );
    expect(next.ok, next.message).toBe(true);
  });

  it("does not count a failed upload as a published Short and does not create a second copy", async () => {
    const { store, dir } = openStore();
    const created = store.createChannel({ name: "Pilot explainers", niche: "careful explanations" });
    if (!created.ok) return;
    const now = new Date("2026-11-28T02:00:00.000Z");
    const first = await produceShort(
      store,
      { channelId: created.channel.id, topic: "why a kettle lid rattles", sourceNotes: note, outDir: dir },
      engine(passingProbe({ width: 640, height: 360, durationSec: 4 })),
      now,
    );
    expect(first.ok).toBe(false);
    const retry = await produceShort(
      store,
      { channelId: created.channel.id, topic: "why a kettle lid rattles", sourceNotes: note, angle: "mechanism", outDir: dir },
      engine(),
      now,
    );
    expect(retry.ok, retry.message).toBe(true);
    expect(retry.videoId).toBe(first.videoId);
    expect(store.listVideos().filter((video) => video.channelId === created.channel.id)).toHaveLength(1);
    const uploaded = recordWorkerUpload(store, { videoId: retry.videoId || "", ok: false, error: "The upload was rejected." }, now);
    expect(uploaded.ok).toBe(false);
    expect(store.getVideo(retry.videoId || "")?.status).toBe("failed");
    expect(store.publishedToday(created.channel.id, now)).toBe(0);
    expect(store.slotsUsed(created.channel.id, now)).toBe(0);
    expect(store.quotaUsed(sgtDayKey(now))).toBe(0);
    const again = await produceShort(
      store,
      { channelId: created.channel.id, topic: "why a kettle lid rattles", sourceNotes: note, angle: "mechanism", outDir: dir },
      engine(),
      now,
    );
    expect(again.videoId).toBe(first.videoId);
    expect(store.listVideos().filter((video) => video.channelId === created.channel.id)).toHaveLength(1);
    expect(store.getVideo(again.videoId || "")?.status).toBe("approved");
    const published = recordWorkerUpload(
      store,
      { videoId: again.videoId || "", ok: true, youtubeVideoId: "yt-everyday", url: "https://www.youtube.com/shorts/yt-everyday" },
      now,
    );
    expect(published.ok).toBe(true);
    expect(store.publishedToday(created.channel.id, now)).toBe(1);
    expect(store.quotaUsed(sgtDayKey(now))).toBe(1600);
  });
});
