import { youtubeTags } from "../studio/youtube-tags";
import type { VideoMeta } from "@/lib/studio/content";
import type { WhyEpisode, WhyTopic } from "./catalog";
import { WHY_CHANNEL_NAME } from "./channel";

/** Title, description, tags and hashtags for an Everyday Why video. The words come from the written script. */

export const WHY_HASHTAGS = ["#EverydayWhy", "#ScienceInUrdu", "#UrduScience"];

function hashtag(text: string) {
  return `#${text.replace(/[^A-Za-z0-9]+/g, "")}`;
}

function firstSentences(episode: WhyEpisode, count: number) {
  const lines = episode.chapters.flatMap((chapter) => chapter.scenes.flatMap((scene) => scene.lines.map((line) => line.ur)));
  return lines.slice(0, count).join(" ");
}

export function whyMeta(topic: WhyTopic, episode: WhyEpisode): VideoMeta {
  const hashtags = [...WHY_HASHTAGS, hashtag(topic.category)].filter((tag, index, all) => tag.length > 1 && all.indexOf(tag) === index).slice(0, 5);
  const description = [
    episode.title_ur,
    "",
    firstSentences(episode, 3),
    "",
    "اس ویڈیو میں:",
    ...episode.chapters.map((chapter) => `• ${chapter.name}`),
    "",
    "ذرائع (Sources):",
    ...episode.sources.map((source) => `• ${source.name}: ${source.url}`),
    "",
    `${WHY_CHANNEL_NAME}: روزمرہ چیزوں کے پیچھے چھپی سائنس، آسان اردو میں۔ ہر روز ایک نیا سوال۔`,
    "آواز کمپیوٹر سے بنائی گئی ہے (Kokoro text-to-speech)۔ تصویریں اور موسیقی اسی چینل کی اپنی بنائی ہوئی ہیں۔",
    `${topic.title} — explained in Urdu.`,
    "",
    hashtags.join(" "),
  ].join("\n");
  const words = topic.title
    .replace(/[^A-Za-z0-9 ]+/g, " ")
    .toLowerCase()
    .split(/\s+/)
    .filter((word) => word.length > 3 && !["does", "what", "when", "where", "which", "there", "their", "they", "have", "with", "from", "into", "that", "this"].includes(word));
  const tags = [
    WHY_CHANNEL_NAME,
    "science in urdu",
    "urdu science",
    "سائنس",
    topic.category.toLowerCase(),
    topic.title.toLowerCase().replace(/[?]/g, ""),
    ...words,
    "everyday science",
    "why",
  ].filter((tag, index, all) => all.indexOf(tag) === index);
  const kept = youtubeTags(tags);
  return { title: episode.title.slice(0, 100), description: description.slice(0, 4900), tags: kept, hashtags };
}

export function whyPlaylist(topic: WhyTopic) {
  return {
    title: `${topic.category} | ${WHY_CHANNEL_NAME} (Urdu)`.slice(0, 150),
    description: `${WHY_CHANNEL_NAME}: every ${topic.category} video, explained in Urdu. A new question every day.`,
  };
}

export function whyShortMeta(topic: WhyTopic, episode: WhyEpisode, meta: VideoMeta, videoUrl: string) {
  let title = `${episode.title_ur} #shorts`;
  if (title.length > 100) title = title.slice(0, 100);
  const description = [
    episode.title_ur,
    "",
    `پوری ویڈیو یہاں دیکھیں: ${videoUrl}`,
    "",
    `${WHY_CHANNEL_NAME} کو سبسکرائب کیجیے، ہر روز ایک نیا سوال۔`,
    "",
    ["#shorts", ...meta.hashtags].slice(0, 5).join(" "),
  ].join("\n");
  return { title, description, tags: youtubeTags(meta.tags) };
}

export const WHY_LABELS = { chaptersLabel: "ابواب:", moreLabel: "اسی طرح کی مزید ویڈیوز:", shortLabel: "⏱ ایک منٹ میں:" };

/** The Facebook post: the description, the YouTube link, then the hashtags once at the end. */
export function whyFacebookCaption(meta: VideoMeta, youtubeUrl?: string) {
  const tags = meta.hashtags.join(" ");
  const body = tags && meta.description.endsWith(tags) ? meta.description.slice(0, -tags.length) : meta.description;
  const parts = [body.trim()];
  if (youtubeUrl) parts.push("", `یوٹیوب پر دیکھیں اور سبسکرائب کیجیے: ${youtubeUrl}`);
  parts.push("", meta.hashtags.join(" "));
  return parts.join("\n").slice(0, 5000);
}
