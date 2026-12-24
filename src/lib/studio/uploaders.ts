import { readFileSync, writeFileSync } from "fs";
import { readFile } from "fs/promises";
import { basename, join } from "path";
import { finalDescription, type Chapter } from "./marketing";
import { youtubeTags } from "./youtube-tags";
import type { MarketingInstruction, StudioPlatform, StudioUploadInstruction } from "./publish";

/** Runs on the laptop. Uploads the finished file with the one-time token the desk handed over. */

type UploadResult = { ok: boolean; url?: string; message: string };

function redact(text: string, secret: string) {
  return secret ? text.split(secret).join("[redacted]") : text;
}

function googleHost(value: string | null) {
  try {
    const url = new URL(value || "");
    return url.protocol === "https:" && (url.hostname === "www.googleapis.com" || url.hostname.endsWith(".googleapis.com"));
  } catch {
    return false;
  }
}

export async function uploadStudioYoutube(input: {
  file: string;
  thumbnail?: string | null;
  accessToken: string;
  video: Extract<StudioUploadInstruction, { platform: "youtube" }>["video"];
  fetchImpl?: typeof fetch;
}): Promise<UploadResult> {
  const fetchImpl = input.fetchImpl || fetch;
  const bytes = await readFile(input.file);
  const { privacyStatus, selfDeclaredMadeForKids, containsSyntheticMedia, defaultLanguage, ...snippet } = input.video;
  const language = defaultLanguage || "en";
  const start = await fetchImpl("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${input.accessToken}`,
      "Content-Type": "application/json; charset=UTF-8",
      "X-Upload-Content-Type": "video/mp4",
      "X-Upload-Content-Length": String(bytes.length),
    },
    body: JSON.stringify({ snippet: { ...snippet, tags: youtubeTags(snippet.tags), defaultLanguage: language, defaultAudioLanguage: language }, status: { privacyStatus, selfDeclaredMadeForKids, containsSyntheticMedia } }),
  });
  const location = start.headers.get("location");
  if (!start.ok || !googleHost(location)) {
    const body = (await start.json().catch(() => ({}))) as { error?: { message?: string } };
    return { ok: false, message: body.error?.message || "YouTube did not open an upload session." };
  }
  const put = await fetchImpl(location!, { method: "PUT", headers: { "Content-Type": "video/mp4", "Content-Length": String(bytes.length) }, body: new Uint8Array(bytes) });
  const json = (await put.json().catch(() => ({}))) as { id?: string; status?: { privacyStatus?: string }; error?: { message?: string } };
  if (!json.id) return { ok: false, message: json.error?.message || "YouTube did not return a video id." };
  const notes = [selfDeclaredMadeForKids ? "Uploaded to YouTube as Made for Kids." : "Uploaded to YouTube (not made for kids)."];
  if (json.status?.privacyStatus && json.status.privacyStatus !== privacyStatus) {
    notes.push(`YouTube kept it ${json.status.privacyStatus}. Google locks uploads from an unaudited API project to private; publish it from YouTube Studio, or ask Google for the free API audit.`);
  }
  if (input.thumbnail) {
    const image = await readFile(input.thumbnail).catch(() => null);
    if (image) {
      const thumb = await fetchImpl(`https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=${encodeURIComponent(json.id)}`, {
        method: "POST",
        headers: { Authorization: `Bearer ${input.accessToken}`, "Content-Type": input.thumbnail.toLowerCase().endsWith(".png") ? "image/png" : "image/jpeg" },
        body: new Uint8Array(image),
      });
      notes.push(thumb.ok ? "Thumbnail set." : "The thumbnail was not accepted (custom thumbnails need a phone-verified channel).");
    }
  }
  return { ok: true, url: `https://www.youtube.com/watch?v=${json.id}`, message: notes.join(" ") };
}

export async function uploadStudioFacebook(input: {
  file: string;
  pageId: string;
  accessToken: string;
  graphVersion: string;
  video: { title: string; description: string };
  fetchImpl?: typeof fetch;
}): Promise<UploadResult> {
  const fetchImpl = input.fetchImpl || fetch;
  const bytes = await readFile(input.file);
  const form = new FormData();
  form.set("access_token", input.accessToken);
  form.set("title", input.video.title);
  form.set("description", input.video.description);
  form.set("published", "true");
  form.set("source", new Blob([new Uint8Array(bytes)], { type: "video/mp4" }), basename(input.file));
  const response = await fetchImpl(`https://graph-video.facebook.com/${input.graphVersion}/${encodeURIComponent(input.pageId)}/videos`, { method: "POST", body: form });
  const json = (await response.json().catch(() => ({}))) as { id?: string; error?: { message?: string } };
  if (!response.ok || !json.id) return { ok: false, message: json.error?.message || "Facebook did not return a video id." };
  return { ok: true, url: `https://www.facebook.com/${input.pageId}/videos/${json.id}`, message: "Posted on the Facebook Page." };
}

type Marketing = Extract<MarketingInstruction, { marketing: true }>;
/** What the Marketing Agent finished for one video, kept in the run folder so a retry never adds a second Short. */
type MarketingProgress = { playlistId?: string; playlistAdded?: boolean; shortId?: string; described?: boolean };

const YT = "https://www.googleapis.com/youtube/v3";

async function youtubeJson(fetchImpl: typeof fetch, url: string, token: string, init: { method?: string; body?: unknown } = {}) {
  const response = await fetchImpl(url, {
    method: init.method || "GET",
    headers: { Authorization: `Bearer ${token}`, ...(init.body ? { "Content-Type": "application/json; charset=UTF-8" } : {}) },
    ...(init.body ? { body: JSON.stringify(init.body) } : {}),
  });
  const json = (await response.json().catch(() => ({}))) as Record<string, unknown> & { error?: { message?: string } };
  if (!response.ok) throw new Error(json.error?.message || `YouTube answered ${response.status}.`);
  return json;
}

/** Finds the category playlist on the channel, or makes it. */
async function categoryPlaylist(fetchImpl: typeof fetch, token: string, playlist: Marketing["playlist"], language = "en") {
  let page = "";
  for (let n = 0; n < 5; n += 1) {
    const list = (await youtubeJson(fetchImpl, `${YT}/playlists?part=snippet&mine=true&maxResults=50${page ? `&pageToken=${encodeURIComponent(page)}` : ""}`, token)) as {
      items?: Array<{ id: string; snippet?: { title?: string } }>;
      nextPageToken?: string;
    };
    const found = (list.items || []).find((item) => item.snippet?.title === playlist.title);
    if (found) return found.id;
    if (!list.nextPageToken) break;
    page = list.nextPageToken;
  }
  const made = (await youtubeJson(fetchImpl, `${YT}/playlists?part=snippet,status`, token, {
    method: "POST",
    body: { snippet: { title: playlist.title, description: playlist.description, defaultLanguage: language }, status: { privacyStatus: "public" } },
  })) as { id?: string };
  if (!made.id) throw new Error("YouTube did not make the playlist.");
  return made.id;
}

/**
 * Runs on the laptop after the YouTube upload: puts the video in its category playlist, uploads the sing-along Short,
 * and rewrites the description with the measured chapters and both links. Each part is done once.
 */
export async function runStudioMarketing(input: { instruction: Marketing; runDir: string; shortFile?: string | null; fetchImpl?: typeof fetch }): Promise<UploadResult & { playlistUrl?: string }> {
  const fetchImpl = input.fetchImpl || fetch;
  const { instruction: job } = input;
  const token = job.accessToken;
  const file = join(input.runDir, "marketing.json");
  let progress: MarketingProgress = {};
  try {
    progress = JSON.parse(readFileSync(file, "utf8")) as MarketingProgress;
  } catch {
    progress = {};
  }
  const save = () => writeFileSync(file, JSON.stringify(progress, null, 2));
  const notes: string[] = [];
  try {
    if (!progress.playlistId) {
      progress.playlistId = await categoryPlaylist(fetchImpl, token, job.playlist, job.video.defaultLanguage);
      save();
    }
    if (!progress.playlistAdded) {
      await youtubeJson(fetchImpl, `${YT}/playlistItems?part=snippet`, token, {
        method: "POST",
        body: { snippet: { playlistId: progress.playlistId, resourceId: { kind: "youtube#video", videoId: job.videoId } } },
      });
      progress.playlistAdded = true;
      save();
    }
    notes.push(`Added to the playlist "${job.playlist.title}".`);
    if (job.short && input.shortFile && !progress.shortId) {
      const short = await uploadStudioYoutube({
        file: input.shortFile,
        accessToken: token,
        video: {
          ...job.short,
          categoryId: job.video.categoryId,
          privacyStatus: "public",
          selfDeclaredMadeForKids: job.madeForKids ?? true,
          containsSyntheticMedia: true,
          ...(job.video.defaultLanguage ? { defaultLanguage: job.video.defaultLanguage } : {}),
        },
        fetchImpl,
      });
      if (!short.ok || !short.url) throw new Error(`The Short was not uploaded: ${short.message}`);
      progress.shortId = new URL(short.url).searchParams.get("v") || undefined;
      save();
    }
    if (progress.shortId) notes.push("The Short is uploaded.");
    else if (job.short) notes.push("No Short this time (the laptop could not cut one).");
    else notes.push("No Short for this topic.");
    const playlistUrl = `https://www.youtube.com/playlist?list=${progress.playlistId}`;
    const shortUrl = progress.shortId ? `https://www.youtube.com/shorts/${progress.shortId}` : undefined;
    if (!progress.described) {
      const description = finalDescription(
        { title: job.video.title, description: job.video.description, tags: job.video.tags, hashtags: job.video.hashtags || [] },
        { chapters: job.chapters as Chapter[], playlistUrl, shortUrl, ...(job.labels || {}) },
      );
      await youtubeJson(fetchImpl, `${YT}/videos?part=snippet`, token, {
        method: "PUT",
        body: {
          id: job.videoId,
          snippet: {
            title: job.video.title,
            description,
            tags: youtubeTags(job.video.tags),
            categoryId: job.video.categoryId,
            defaultLanguage: job.video.defaultLanguage || "en",
            defaultAudioLanguage: job.video.defaultLanguage || "en",
          },
        },
      });
      progress.described = true;
      save();
    }
    notes.push(job.chapters.length >= 3 ? `The description has ${job.chapters.length} chapters and the links.` : "The description has the playlist link.");
    return { ok: true, url: shortUrl, playlistUrl, message: notes.join(" ") };
  } catch (error) {
    const done = notes.length ? ` Done so far: ${notes.join(" ")}` : "";
    return { ok: false, message: `${error instanceof Error ? error.message : "The Marketing Agent stopped."}${done}` };
  }
}

/** Asks the desk, uploads, and reports, for YouTube then Facebook, then the Marketing Agent. Used once the laptop has finished and checked the video. */
export async function publishStudioRun(input: {
  deskUrl: string;
  headers: Record<string, string>;
  runId: string;
  videoFile: string;
  thumbnailFile?: string | null;
  runDir?: string;
  shortFile?: string | null;
  chapters?: Chapter[];
  fetchImpl?: typeof fetch;
  /** The desk's worker routes for this studio: /api/studio/worker (kids) or /api/why/worker (Everyday Why). */
  api?: string;
}) {
  const fetchImpl = input.fetchImpl || fetch;
  const root = input.deskUrl.replace(/\/$/, "");
  const api = `${root}${input.api || "/api/studio/worker"}`;
  const results: Array<{ platform: StudioPlatform | "marketing"; ok: boolean; message: string; url?: string }> = [];
  for (const platform of ["youtube", "facebook"] as const) {
    const asked = await fetchImpl(`${api}/upload`, { method: "POST", headers: input.headers, body: JSON.stringify({ runId: input.runId, platform }) });
    const instruction = (await asked.json().catch(() => null)) as StudioUploadInstruction | null;
    if (!instruction?.upload) {
      results.push({ platform, ok: false, message: instruction?.message || "The desk did not allow the upload." });
      continue;
    }
    let result: UploadResult;
    try {
      result =
        instruction.platform === "youtube"
          ? await uploadStudioYoutube({ file: input.videoFile, thumbnail: input.thumbnailFile, accessToken: instruction.accessToken, video: instruction.video, fetchImpl })
          : await uploadStudioFacebook({ file: input.videoFile, pageId: instruction.pageId, accessToken: instruction.accessToken, graphVersion: instruction.graphVersion, video: instruction.video, fetchImpl });
    } catch (error) {
      result = { ok: false, message: error instanceof Error ? error.message : "The upload stopped." };
    }
    const message = redact(result.message, instruction.accessToken).slice(0, 1900);
    await fetchImpl(`${api}/report`, {
      method: "POST",
      headers: input.headers,
      body: JSON.stringify({ runId: input.runId, agent: platform, status: result.ok ? "done" : "failed", message, ...(result.url ? { url: result.url } : {}) }),
    });
    results.push({ platform, ok: result.ok, message, url: result.url });
  }
  const youtube = results.find((result) => result.platform === "youtube");
  if (input.runDir && youtube && (youtube.ok || /already uploaded/i.test(youtube.message))) {
    results.push(await marketStudioRun({ ...input, runDir: input.runDir, api, fetchImpl }));
  }
  return results;
}

async function marketStudioRun(input: { api: string; headers: Record<string, string>; runId: string; runDir: string; shortFile?: string | null; chapters?: Chapter[]; fetchImpl: typeof fetch }) {
  const asked = await input.fetchImpl(`${input.api}/marketing`, {
    method: "POST",
    headers: input.headers,
    body: JSON.stringify({ runId: input.runId, chapters: input.chapters || [], short: Boolean(input.shortFile) }),
  });
  const instruction = (await asked.json().catch(() => null)) as MarketingInstruction | null;
  if (!instruction?.marketing) {
    return { platform: "marketing" as const, ok: Boolean(instruction && "done" in instruction && instruction.done), message: instruction?.message || "The desk did not answer the Marketing Agent." };
  }
  const result = await runStudioMarketing({ instruction, runDir: input.runDir, shortFile: input.shortFile, fetchImpl: input.fetchImpl });
  const message = redact(result.message, instruction.accessToken).slice(0, 1900);
  await input.fetchImpl(`${input.api}/report`, {
    method: "POST",
    headers: input.headers,
    body: JSON.stringify({
      runId: input.runId,
      agent: "marketing",
      status: result.ok ? "done" : "failed",
      message,
      ...(result.url ? { url: result.url } : {}),
      ...(result.playlistUrl ? { playlistUrl: result.playlistUrl } : {}),
    }),
  });
  return { platform: "marketing" as const, ok: result.ok, message, url: result.url };
}
