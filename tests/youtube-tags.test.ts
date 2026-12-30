import { describe, expect, it } from "vitest";
import { writeMeta } from "@/lib/studio/content";
import { TOPICS } from "@/lib/studio/topics";
import { whyMeta } from "@/lib/why/meta";
import { WHY_TOPICS, whyEpisodeFor } from "@/lib/why/catalog";
import { youtubeTagLength, youtubeTags } from "@/lib/studio/youtube-tags";

describe("YouTube tags", () => {
  it("counts quotes round tags with spaces and stays under 500", () => {
    const many = Array.from({ length: 80 }, (_, i) => `learning song number ${i}`);
    const tags = youtubeTags(many);
    expect(youtubeTagLength(tags)).toBeLessThanOrEqual(450);
    expect(youtubeTags(['a "quoted" <tag>', "x", "Kids, songs", "kids songs"])).toEqual(["a quoted tag", "Kids songs"]);
  });

  it("keeps every kids topic under YouTube's limit", () => {
    for (const topic of TOPICS) {
      const tags = writeMeta(topic).tags;
      expect(youtubeTagLength(tags), topic.title).toBeLessThanOrEqual(450);
      for (const tag of tags) expect(tag).not.toMatch(/[<>",]/);
    }
  });

  it("keeps every written Dunya Ki Sair video under YouTube's limit", () => {
    const episode = whyEpisodeFor(1)!;
    for (const topic of WHY_TOPICS) {
      const tags = whyMeta(topic, episode).tags;
      expect(youtubeTagLength(tags)).toBeLessThanOrEqual(450);
    }
  });
});
