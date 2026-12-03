import { mkdtempSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { ShortsStore } from "../src/lib/shorts/db";
import { describeProduction, loadProduction, productionRequest } from "../src/lib/shorts/production";
import { composeScript, internalSourceNote } from "../src/lib/shorts/script";
import { queueRemoteJob } from "../src/lib/shorts/worker-link";

const stores: ShortsStore[] = [];

function openStore() {
  const dir = mkdtempSync(join(tmpdir(), "shorts-production-"));
  const store = ShortsStore.open(join(dir, "desk.sqlite"), "test-secret-value");
  stores.push(store);
  const created = store.createChannel({ name: "Pilot explainers", niche: "careful explanations", dailyTarget: 3 });
  if (!created.ok) throw new Error(created.reason);
  return { store, channel: created.channel };
}

afterEach(() => {
  while (stores.length) stores.pop()?.close();
});

describe("topic-only production", () => {
  it("fills the note and leaves the angle for the worker", () => {
    const prepared = productionRequest({ topic: "why a kettle lid rattles" });
    expect(prepared.ok).toBe(true);
    if (!prepared.ok) return;
    expect(prepared.sourceNotes.length).toBeGreaterThanOrEqual(40);
    expect(prepared.sourceNotes).toBe(internalSourceNote(prepared.topic));
    expect(prepared.angle).toBeNull();
    expect(productionRequest({ topic: "too short" }).ok).toBe(false);
  });

  it("writes a viewer script without reading the internal note aloud", () => {
    const topic = "why a kettle lid rattles";
    const composed = composeScript({ topic, niche: "home kitchens", sourceNotes: internalSourceNote(topic) });
    expect(composed.ok).toBe(true);
    if (!composed.ok) return;
    expect(composed.narration).not.toContain("Your note says");
    expect(composed.narration).not.toContain("Leave out any number");
    expect(composed.narration).not.toContain("Walk through");
    expect(composed.narration).not.toMatch(/ai-assisted|synthetic voice/i);
    expect(composed.description).toContain("AI-assisted");
    expect(composed.narration.toLowerCase()).toContain("steam");
    const shadow = composeScript({
      topic: "How does a shadow get longer when the Sun moves lower?",
      niche: "everyday science",
      sourceNotes: "How does a shadow get longer when the Sun moves lower? Walk through one plain explanation, then stop. Leave out any number or name that this topic does not already contain. Only what you supplied.",
    });
    expect(shadow.ok).toBe(true);
    if (!shadow.ok) return;
    expect(shadow.narration.toLowerCase()).toContain("shadow");
    expect(shadow.narration.toLowerCase()).toContain("angle");
    expect(shadow.narration).not.toContain("Only what you supplied");
    expect(shadow.narration).not.toContain("Walk through");
    expect(shadow.narration).not.toContain("Leave out any number");
    expect(shadow.scenes.map((scene) => scene.visual)).toEqual(["shadow", "shadow", "shadow", "shadow", "shadow"]);
    expect(new Set(shadow.scenes.map((scene) => scene.stage)).size).toBeGreaterThanOrEqual(4);
    expect(composeScript({ topic: "why a made-up gadget hums", niche: "home", sourceNotes: internalSourceNote("why a made-up gadget hums") }).ok).toBe(false);
    expect(composed.scenes.length).toBeGreaterThanOrEqual(4);
    expect(composed.title.length).toBeGreaterThan(0);
  });

  it("queues a topic the laptop worker can claim", () => {
    const { store, channel } = openStore();
    const prepared = productionRequest({ topic: "why a kettle lid rattles before the boil" });
    if (!prepared.ok) throw new Error(prepared.message);
    const queued = queueRemoteJob(store, { channelId: channel.id, ...prepared });
    expect(queued.ok).toBe(true);
    const claimed = store.claimNextTopic();
    expect(claimed?.topic).toBe("why a kettle lid rattles before the boil");
    expect(claimed?.sourceNotes.length).toBeGreaterThanOrEqual(40);
    expect(claimed?.status).toBe("claimed");
  });

  it("moves a queued short from waiting to video ready", () => {
    const { store, channel } = openStore();
    const prepared = productionRequest({ topic: "why a kettle lid rattles before the boil" });
    if (!prepared.ok) throw new Error(prepared.message);
    const queued = queueRemoteJob(store, { channelId: channel.id, ...prepared });
    if (!queued.ok) throw new Error(queued.message);
    expect(loadProduction(store, queued.jobId)?.phase).toBe("queued");
    store.claimNextTopic();
    expect(describeProduction({ job: store.topic(queued.jobId), video: null, workerOnline: true })?.phase).toBe("creating");
    store.attachTopicResult(queued.jobId, "video-ready-01");
    store.finishTopic(queued.jobId, "done");
    const ready = describeProduction({
      job: store.topic(queued.jobId),
      video: {
        id: "video-ready-01",
        channelId: channel.id,
        title: "How to examine why a kettle lid rattles",
        topic: prepared.topic,
        angle: "mechanism",
        status: "approved",
        script: "",
        description: "",
        tags: [],
        brief: null,
        scenes: [],
        contentIdentity: "worker:video-ready-01",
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
        disclosure: "",
        createdAt: "2026-11-28T02:00:00.000Z",
        uploadedAt: null,
      },
      workerOnline: true,
    });
    expect(ready?.phase).toBe("ready");
    expect(ready?.playable).toBe(false);
    expect(ready?.message).toContain("laptop");
  });
});
