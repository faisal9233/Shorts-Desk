import episodesJson from "./episodes.json";
import topicsJson from "./topics.json";

/**
 * Everyday Why's topic list (places of the world, Lahore first) and its written scripts, both built by
 * scripts/build-why-places.py from Natural Earth and src/lib/why/places. A place gets a video only once
 * its script is written (with sources).
 */

export type WhyTopic = { no: number; title: string; category: string; lat?: number; lon?: number };
export type WhyLine = { ur: string; hi: string; speed?: number; pause?: number; hit?: boolean };
export type WhyScene = { visual: { kind: string; args: string[] }; lines: WhyLine[] };
export type WhyEpisode = {
  no: number;
  place?: string;
  style?: string;
  /** True when the pictures are AI video clips (said so in the description and to YouTube). */
  ai?: boolean;
  title: string;
  title_ur: string;
  category: string;
  thumb_ur: string;
  sources: Array<{ name: string; url: string }>;
  /** The month its facts were last checked against the sources, "YYYY-MM". */
  checked?: string;
  chapters: Array<{ name: string; mood?: string; scenes: WhyScene[] }>;
  words: number;
  minutes: number;
};

export const WHY_TOPICS = topicsJson as WhyTopic[];
const EPISODES = episodesJson as unknown as Record<string, WhyEpisode>;

const BY_NO = new Map(WHY_TOPICS.map((topic) => [topic.no, topic]));

export function whyTopicByNo(no: number) {
  return BY_NO.get(no) || null;
}

export function whyEpisodeFor(no: number): WhyEpisode | null {
  return EPISODES[String(no)] || null;
}

export function writtenScripts() {
  return Object.keys(EPISODES).length;
}
