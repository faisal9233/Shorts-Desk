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

/** Big files go up in pieces: one long request dies when the home internet hiccups or Node's timer runs out. */
export const UPLOAD_CHUNK = 8 * 1024 * 1024; // a multiple of 256 KiB, as YouTube asks
const TRIES = 5;
const pause = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

/** "fetch failed" alone says nothing: add the network reason Node keeps in error.cause. */
export function networkMessage(error: unknown, fallback: string) {
  if (!(error instanceof Error)) return fallback;
  const cause = (error as Error & { cause?: { code?: string; message?: string } }).cause;
  const detail = cause ? [cause.code, cause.message].filter(Boolean).join(" ") : "";
  const base = error.message === "fetch failed" ? "The laptop lost the connection during the upload" : error.message;
  return detail ? `${base} (${detail}). It is tried again on the next check.` : `${base}. It is tried again on the next check.`;
}

async function withRetry<T>(work: () => Promise<T>, wait = 2000): Promise<T> {
  let last: unknown;
  for (let attempt = 0; attempt < TRIES; attempt++) {
    try {
      return await work();
    } catch (error) {
      last = error;
      if (attempt < TRIES - 1) await pause(wait * 2 ** attempt);
    }
  }
  throw last;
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
  retryWaitMs?: number;
}): Promise<UploadResult> {
  const fetchImpl = input.fetchImpl || fetch;
  const bytes = await readFile(input.file);
  const { privacyStatus, selfDeclaredMadeForKids, containsSyntheticMedia, defaultLanguage, ...snippet } = input.video;
  const language = defaultLanguage || "en";
  const start = await withRetry(() => fetchImpl("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${input.accessToken}`,
      "Content-Type": "application/json; charset=UTF-8",
      "X-Upload-Content-Type": "video/mp4",
      "X-Upload-Content-Length": String(bytes.length),
    },
    body: JSON.stringify({ snippet: { ...snippet, tags: youtubeTags(snippet.tags), defaultLanguage: language, defaultAudioLanguage: language }, status: { privacyStatus, selfDeclaredMadeForKids, containsSyntheticMedia } }),
    }), input.retryWaitMs);
  const location = start.headers.get("location");
  if (!start.ok || !googleHost(location)) {
    const body = (await start.json().catch(() => ({}))) as { error?: { message?: string } };
    return { ok: false, message: body.error?.message || "YouTube did not open an upload session." };
  }
  const json = await sendYoutubeChunks(location!, bytes, fetchImpl, input.retryWaitMs);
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

type YoutubeDone = { id?: string; status?: { privacyStatus?: string }; error?: { message?: string } };

/** YouTube's resumable upload: 308 means "got it, send the rest"; after a dropped piece, ask where it stopped. */
async function sendYoutubeChunks(location: string, bytes: Buffer, fetchImpl: typeof fetch, wait = 2000): Promise<YoutubeDone> {
  const total = bytes.length;
  let offset = 0;
  const resumeFrom = (range: string | null) => (range ? Number(range.split("-")[1]) + 1 : 0);
  while (true) {
    const end = Math.min(offset + UPLOAD_CHUNK, total);
    const from = offset;
    const response = await withRetry(async () => {
      try {
        return await fetchImpl(location, {
          method: "PUT",
          headers: { "Content-Type": "video/mp4", "Content-Length": String(end - from), "Content-Range": `bytes ${from}-${end - 1}/${total}` },
          body: new Uint8Array(bytes.subarray(from, end)),
        });
      } catch (error) {
        // Ask YouTube how much arrived; if it has the piece, carry on from there.
        const status = await fetchImpl(location, { method: "PUT", headers: { "Content-Length": "0", "Content-Range": `bytes */${total}` } }).catch(() => null);
        if (status && status.status === 308 && resumeFrom(status.headers.get("range")) > from) return status;
        if (status && (status.status === 200 || status.status === 201)) return status;
        throw error;
      }
    }, wait);
    if (response.status === 308) {
      offset = resumeFrom(response.headers.get("range"));
      if (offset >= total) offset = total - 1;
      continue;
    }
    return (await response.json().catch(() => ({}))) as YoutubeDone;
  }
}

export async function uploadStudioFacebook(input: {
  file: string;
  pageId: string;
  accessToken: string;
  graphVersion: string;
  video: { title: string; description: string };
  fetchImpl?: typeof fetch;
  retryWaitMs?: number;
}): Promise<UploadResult> {
  const fetchImpl = input.fetchImpl || fetch;
  const bytes = await readFile(input.file);
  if (bytes.length > UPLOAD_CHUNK) return uploadFacebookInPieces({ ...input, fetchImpl }, bytes);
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

type FacebookPhase = { video_id?: string; upload_session_id?: string; start_offset?: string; end_offset?: string; success?: boolean; error?: { message?: string } };

/** Facebook's resumable video upload: start, send each piece Facebook asks for, then finish with the title. */
async function uploadFacebookInPieces(
  input: { pageId: string; accessToken: string; graphVersion: string; file: string; video: { title: string; description: string }; fetchImpl: typeof fetch; retryWaitMs?: number },
  bytes: Buffer,
): Promise<UploadResult> {
  const url = `https://graph-video.facebook.com/${input.graphVersion}/${encodeURIComponent(input.pageId)}/videos`;
  const phase = async (fields: Record<string, string | Blob>) =>
    withRetry(async () => {
      const form = new FormData();
      form.set("access_token", input.accessToken);
      for (const [key, value] of Object.entries(fields)) {
        if (value instanceof Blob) form.set(key, value, basename(input.file));
        else form.set(key, value);
      }
      const response = await input.fetchImpl(url, { method: "POST", body: form });
      const json = (await response.json().catch(() => ({}))) as FacebookPhase;
      if (!response.ok && response.status >= 500) throw new Error(json.error?.message || `Facebook answered ${response.status}.`);
      return { ok: response.ok, json };
    }, input.retryWaitMs);
  const start = await phase({ upload_phase: "start", file_size: String(bytes.length) });
  if (!start.ok || !start.json.upload_session_id || !start.json.video_id) return { ok: false, message: start.json.error?.message || "Facebook did not open an upload session." };
  const session = start.json.upload_session_id;
  let from = Number(start.json.start_offset || 0);
  let to = Number(start.json.end_offset || 0);
  while (from < to) {
    const piece = await phase({ upload_phase: "transfer", upload_session_id: session, start_offset: String(from), video_file_chunk: new Blob([new Uint8Array(bytes.subarray(from, to))], { type: "video/mp4" }) });
    if (!piece.ok) return { ok: false, message: piece.json.error?.message || "Facebook stopped taking the video." };
    from = Number(piece.json.start_offset);
    to = Number(piece.json.end_offset);
  }
  const done = await phase({ upload_phase: "finish", upload_session_id: session, title: input.video.title, description: input.video.description, published: "true" });
  if (!done.ok || done.json.success === false) return { ok: false, message: done.json.error?.message || "Facebook did not finish the video." };
  return { ok: true, url: `https://www.facebook.com/${input.pageId}/videos/${start.json.video_id}`, message: "Posted on the Facebook Page." };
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
    return { ok: false, message: `${networkMessage(error, "The Marketing Agent stopped.")}${done}` };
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
  /** The desk's worker routes for this studio: /api/studio/worker (kids) or /api/why/worker (Dunya Ki Sair). */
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
      result = { ok: false, message: networkMessage(error, "The upload stopped.") };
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
