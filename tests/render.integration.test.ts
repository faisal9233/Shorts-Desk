import { mkdtempSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterAll, describe, expect, it } from "vitest";
import { ShortsStore } from "../src/lib/shorts/db";
import { pythonEngine } from "../src/lib/shorts/engine";
import { produceShort } from "../src/lib/shorts/pipeline";

const dir = mkdtempSync(join(tmpdir(), "shorts-render-"));
const store = ShortsStore.open(join(dir, "desk.sqlite"), "test-secret");

afterAll(() => {
  store.close();
  delete process.env.SHORTS_STUDIO_FIXTURE;
});

describe.skipIf(process.env.SHORTS_SKIP_STUDIO === "1")("local renderer", () => {
  it("renders a 1080x1920 Short and holds it unpublished", async () => {
    const created = store.createChannel({ name: "Pilot explainers", niche: "careful explanations" });
    expect(created.ok).toBe(true);
    if (!created.ok) return;
    process.env.SHORTS_STUDIO_FIXTURE = "1";
    const result = await produceShort(
      store,
      {
        channelId: created.channel.id,
        topic: "why a kettle lid rattles",
        sourceNotes: "Steam pushes the loose lid a moment before the water in this glass kettle looks violent.",
        angle: "mechanism",
        outDir: dir,
      },
      pythonEngine(),
      new Date("2026-11-28T02:00:00.000Z"),
    );
    expect(result.ok, result.message).toBe(true);
    if (!result.videoId) return;
    const video = store.getVideo(result.videoId);
    expect(video?.status).toBe("approved");
    expect(video?.quality?.checks.find((item) => item.id === "female_voice")?.passed).toBe(true);
    expect(video?.width).toBe(1080);
    expect(video?.height).toBe(1920);
    expect(video?.youtubeVideoId).toBeNull();
    expect(store.queueFor(result.videoId)?.state).toBe("waiting_publish");
  });
});
