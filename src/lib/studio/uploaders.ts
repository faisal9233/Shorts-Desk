import { readFile } from "fs/promises";
import { basename } from "path";
import type { StudioPlatform, StudioUploadInstruction } from "./publish";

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
  const { privacyStatus, selfDeclaredMadeForKids, containsSyntheticMedia, ...snippet } = input.video;
  const start = await fetchImpl("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${input.accessToken}`,
      "Content-Type": "application/json; charset=UTF-8",
      "X-Upload-Content-Type": "video/mp4",
      "X-Upload-Content-Length": String(bytes.length),
    },
    body: JSON.stringify({ snippet: { ...snippet, defaultLanguage: "en", defaultAudioLanguage: "en" }, status: { privacyStatus, selfDeclaredMadeForKids, containsSyntheticMedia } }),
  });
  const location = start.headers.get("location");
  if (!start.ok || !googleHost(location)) {
    const body = (await start.json().catch(() => ({}))) as { error?: { message?: string } };
    return { ok: false, message: body.error?.message || "YouTube did not open an upload session." };
  }
  const put = await fetchImpl(location!, { method: "PUT", headers: { "Content-Type": "video/mp4", "Content-Length": String(bytes.length) }, body: new Uint8Array(bytes) });
  const json = (await put.json().catch(() => ({}))) as { id?: string; status?: { privacyStatus?: string }; error?: { message?: string } };
  if (!json.id) return { ok: false, message: json.error?.message || "YouTube did not return a video id." };
  const notes = [`Uploaded to YouTube as Made for Kids.`];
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

/** Asks the desk, uploads, and reports, for YouTube then Facebook. Used once the laptop has finished and checked the video. */
export async function publishStudioRun(input: {
  deskUrl: string;
  headers: Record<string, string>;
  runId: string;
  videoFile: string;
  thumbnailFile?: string | null;
  fetchImpl?: typeof fetch;
}) {
  const fetchImpl = input.fetchImpl || fetch;
  const root = input.deskUrl.replace(/\/$/, "");
  const results: Array<{ platform: StudioPlatform; ok: boolean; message: string; url?: string }> = [];
  for (const platform of ["youtube", "facebook"] as const) {
    const asked = await fetchImpl(`${root}/api/studio/worker/upload`, { method: "POST", headers: input.headers, body: JSON.stringify({ runId: input.runId, platform }) });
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
    await fetchImpl(`${root}/api/studio/worker/report`, {
      method: "POST",
      headers: input.headers,
      body: JSON.stringify({ runId: input.runId, agent: platform, status: result.ok ? "done" : "failed", message, ...(result.url ? { url: result.url } : {}) }),
    });
    results.push({ platform, ok: result.ok, message, url: result.url });
  }
  return results;
}
