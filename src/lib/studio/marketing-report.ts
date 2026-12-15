import type { ShortsStore } from "../shorts/db";
import type { StudioDb } from "./db";
import { dayKey, listRuns } from "./engine";
import { youtubeIdOf } from "./marketing";
import { youtubeAccess } from "./publish";
import { topicByNo } from "./topics";

/** The Marketing Agent's weekly report: views and likes of the recent videos (and their Shorts), read from YouTube. */

export type ReportRow = { topicNo: number; title: string; category: string; day: string; url: string; views: number; likes: number; shortViews: number };
export type MarketingReport =
  | { ok: false; message: string }
  | { ok: true; at: string; weekViews: number; weekVideos: number; rows: ReportRow[]; top: ReportRow[]; bestCategory: { name: string; average: number } | null };

const CACHE_MS = 30 * 60_000;
let cache: { key: string; at: number; value: MarketingReport } | null = null;

type Stats = { id: string; statistics?: { viewCount?: string; likeCount?: string } };

export async function marketingReport(
  db: StudioDb,
  store: ShortsStore,
  env: { clientId?: string; clientSecret?: string },
  now = new Date(),
  fetchImpl: typeof fetch = fetch,
): Promise<MarketingReport> {
  const runs = listRuns(db, 60).filter((run) => youtubeIdOf(run.output.youtubeUrl));
  if (!runs.length) return { ok: false, message: "The report starts after the first video is on YouTube." };
  const ids = new Set<string>();
  for (const run of runs) {
    ids.add(youtubeIdOf(run.output.youtubeUrl)!);
    const short = youtubeIdOf(run.output.shortUrl);
    if (short) ids.add(short);
  }
  const list = [...ids].slice(0, 50);
  const key = list.join(",");
  if (cache && cache.key === key && now.getTime() - cache.at < CACHE_MS) return cache.value;

  const access = await youtubeAccess(store, env, now, fetchImpl);
  if (!access.ok) return { ok: false, message: access.message };
  let items: Stats[] = [];
  try {
    const response = await fetchImpl(`https://www.googleapis.com/youtube/v3/videos?part=statistics&id=${encodeURIComponent(key)}`, {
      headers: { Authorization: `Bearer ${access.accessToken}` },
    });
    const json = (await response.json().catch(() => ({}))) as { items?: Stats[]; error?: { message?: string } };
    if (!response.ok) return { ok: false, message: json.error?.message || "YouTube did not send the numbers." };
    items = json.items || [];
  } catch {
    return { ok: false, message: "YouTube could not be reached for the numbers." };
  }
  const stats = new Map(items.map((item) => [item.id, { views: Number(item.statistics?.viewCount || 0), likes: Number(item.statistics?.likeCount || 0) }]));
  const rows: ReportRow[] = runs.map((run) => {
    const topic = topicByNo(run.topicNo);
    const main = stats.get(youtubeIdOf(run.output.youtubeUrl)!) || { views: 0, likes: 0 };
    const short = stats.get(youtubeIdOf(run.output.shortUrl) || "") || { views: 0, likes: 0 };
    return {
      topicNo: run.topicNo,
      title: topic?.title || `Topic ${run.topicNo}`,
      category: topic?.category || "",
      day: run.dayKey,
      url: run.output.youtubeUrl!,
      views: main.views,
      likes: main.likes + short.likes,
      shortViews: short.views,
    };
  });
  const weekStart = dayKey(new Date(now.getTime() - 6 * 86_400_000));
  const week = rows.filter((row) => row.day >= weekStart);
  const byCategory = new Map<string, number[]>();
  for (const row of rows) byCategory.set(row.category, [...(byCategory.get(row.category) || []), row.views + row.shortViews]);
  const best = [...byCategory.entries()]
    .map(([name, views]) => ({ name, average: Math.round(views.reduce((a, b) => a + b, 0) / views.length) }))
    .sort((a, b) => b.average - a.average)[0];
  const value: MarketingReport = {
    ok: true,
    at: now.toISOString(),
    weekViews: week.reduce((sum, row) => sum + row.views + row.shortViews, 0),
    weekVideos: week.length,
    rows,
    top: [...rows].sort((a, b) => b.views + b.shortViews - (a.views + a.shortViews)).slice(0, 5),
    bestCategory: best && best.average > 0 ? best : null,
  };
  cache = { key, at: now.getTime(), value };
  return value;
}

/** Tests start from an empty cache. */
export function clearMarketingReportCache() {
  cache = null;
}
