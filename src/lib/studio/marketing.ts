import { CHANNEL_NAME, type VideoMeta } from "./content";
import type { StudioTopic } from "./topics";
import { youtubeTags } from "./youtube-tags";

/**
 * The Marketing Agent's words. Shared by the desk (which plans the work) and the laptop (which does it),
 * so the description, the playlist and the Short read the same everywhere.
 */

export type Chapter = { at: number; name: string };

export const SHORT_HASHTAGS = ["#shorts", "#kidssongs", "#kidslearning"];

/** YouTube reads chapters from "m:ss Name" lines that start at 0:00. */
export function chapterLines(chapters: Chapter[]) {
  return chapters.map((chapter) => {
    const total = Math.max(0, Math.round(chapter.at));
    const hours = Math.floor(total / 3600);
    const minutes = Math.floor((total % 3600) / 60);
    const seconds = String(total % 60).padStart(2, "0");
    const time = hours ? `${hours}:${String(minutes).padStart(2, "0")}:${seconds}` : `${minutes}:${seconds}`;
    return `${time} ${chapter.name}`;
  });
}

/** One playlist per category, so a child who likes one video finds the next one. */
export function playlistFor(topic: Pick<StudioTopic, "category">) {
  return {
    title: `${topic.category} | ${CHANNEL_NAME} Learning Cartoons`.slice(0, 150),
    description: `Every ${topic.category} video from ${CHANNEL_NAME}: fun learning cartoons for kids with Faisal and his farm friends. A new video every day.`,
  };
}

function bodyOf(meta: VideoMeta) {
  let body = meta.description;
  const tags = meta.hashtags.join(" ");
  if (tags && body.endsWith(tags)) body = body.slice(0, -tags.length);
  // Older videos had planned (not measured) chapters: drop them, the real ones replace them.
  body = body.replace(/\n*(?:Chapters|ابواب):\n(?:\d+:\d{2}(?::\d{2})? [^\n]*\n?)*/g, "\n");
  return body.replace(/\n{3,}/g, "\n\n").trim();
}

/** The full video's description after upload: the real chapters and links to the playlist and the Short. */
export function finalDescription(meta: VideoMeta, extra: { chapters?: Chapter[]; playlistUrl?: string; shortUrl?: string; shortLabel?: string; moreLabel?: string; chaptersLabel?: string }) {
  const lines = [bodyOf(meta)];
  const chapters = chapterLines(extra.chapters || []);
  if (chapters.length >= 3) lines.push("", extra.chaptersLabel || "Chapters:", ...chapters);
  if (extra.playlistUrl) lines.push("", `▶ ${extra.moreLabel || "More videos like this:"} ${extra.playlistUrl}`);
  if (extra.shortUrl) lines.push(`${extra.shortLabel || "🎵 Sing the song in one minute:"} ${extra.shortUrl}`);
  if (meta.hashtags.length) lines.push("", meta.hashtags.join(" "));
  return lines.join("\n").slice(0, 4900);
}

/** The Short cut from the song: its title, description and tags. */
export function shortMeta(topic: Pick<StudioTopic, "title" | "friend">, meta: VideoMeta, videoUrl: string) {
  let title = `${topic.title} Song | Sing Along with ${CHANNEL_NAME} #shorts`;
  if (title.length > 100) title = `${topic.title} Song #shorts`.slice(0, 100);
  const description = [
    `Sing along with Faisal and ${topic.friend.split(" ")[0] || "Bunny"}! 🎵`,
    "",
    `Watch the full learning video: ${videoUrl}`,
    "",
    `Subscribe to ${CHANNEL_NAME} for a new learning cartoon every day.`,
    "Made for kids. Characters, voices and music are made with computer tools.",
    "",
    [...SHORT_HASHTAGS, ...meta.hashtags.filter((tag) => !SHORT_HASHTAGS.includes(tag))].slice(0, 5).join(" "),
  ].join("\n");
  return { title, description, tags: youtubeTags(meta.tags) };
}

/** The Facebook post: the description with the YouTube link near the top. */
export function facebookCaption(meta: VideoMeta, youtubeUrl?: string) {
  const body = bodyOf(meta);
  const parts = [body];
  if (youtubeUrl) parts.push("", `Watch on YouTube and subscribe: ${youtubeUrl}`);
  parts.push("", [...meta.hashtags, "#faisalandbunny", "#kidsvideos"].join(" "));
  return parts.join("\n").slice(0, 5000);
}

export function youtubeIdOf(url: string | undefined | null) {
  if (!url) return null;
  try {
    const parsed = new URL(url);
    if (parsed.hostname.endsWith("youtube.com")) return parsed.searchParams.get("v") || parsed.pathname.split("/").filter(Boolean).pop() || null;
    if (parsed.hostname === "youtu.be") return parsed.pathname.slice(1) || null;
  } catch {
    return null;
  }
  return null;
}

/** Playlists and editing a description need the full YouTube permission, not only upload. */
export function canManageYoutube(scope: string) {
  return scope.split(/\s+/).some((item) => item === "https://www.googleapis.com/auth/youtube" || item === "https://www.googleapis.com/auth/youtube.force-ssl");
}

/** Words that name a Prophet. Such a topic never gets a Short (the owner's rule); its full video is made as usual. */
export const PROPHET_WORDS = /\b(prophets?|nabi|nabawi|pbuh|peace be upon him|rasool|rasul|hazrat|nuh|noah|yunus|jonah|musa|moses|ibrahim|abraham|yusuf|isa|jesus|sulaiman|solomon|dawud|ismail|ishmael|ayub|yaqub|salih|idris|zakariya|yahya|harun|ishaq|ilyas|shuaib|muhammad(?!\s+(?:ali|iqbal)))\b/i;

export function mentionsProphet(texts: Array<string | undefined | null>) {
  return texts.some((text) => Boolean(text && PROPHET_WORDS.test(text)));
}
