/**
 * YouTube rejects a video ("invalid video keywords") when its tags are over 500 characters in total.
 * It counts a comma between tags and puts quotes round every tag with a space, so "kids songs" costs 12.
 * This keeps the tags clean and safely under that limit.
 */
export const YOUTUBE_TAG_BUDGET = 450;

export function youtubeTags(tags: readonly string[] | undefined, budget = YOUTUBE_TAG_BUDGET): string[] {
  const kept: string[] = [];
  let used = 0;
  for (const raw of tags || []) {
    const tag = String(raw || "")
      .replace(/[<>"',#\u0000-\u001f]/g, " ")
      .replace(/\s+/g, " ")
      .trim()
      .slice(0, 60)
      .trim();
    if (tag.length < 2 || kept.some((t) => t.toLowerCase() === tag.toLowerCase())) continue;
    const cost = [...tag].length + (tag.includes(" ") ? 2 : 0) + (kept.length ? 1 : 0);
    if (used + cost > budget) continue;
    kept.push(tag);
    used += cost;
  }
  return kept;
}

/** What YouTube counts for a list of tags. */
export function youtubeTagLength(tags: readonly string[]) {
  return tags.reduce((sum, tag, i) => sum + [...tag].length + (tag.includes(" ") ? 2 : 0) + (i ? 1 : 0), 0);
}
