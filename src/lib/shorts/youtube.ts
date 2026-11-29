import { readFile } from "fs/promises";
import type { VideoRecord } from "./types";

function allowedUploadUrl(value: string) {
  try {
    const url = new URL(value);
    const host = url.hostname;
    return (
      url.protocol === "https:" &&
      (host === "www.googleapis.com" || host.endsWith(".googleapis.com") || host.endsWith(".googlevideo.com"))
    );
  } catch {
    return false;
  }
}

export async function fetchMineChannel(accessToken: string, fetchImpl: typeof fetch = fetch) {
  const response = await fetchImpl("https://www.googleapis.com/youtube/v3/channels?part=id&mine=true", {
    headers: { Authorization: `Bearer ${accessToken}` },
  });
  if (!response.ok) return null;
  const body = (await response.json().catch(() => null)) as { items?: Array<{ id?: string }> } | null;
  return body?.items?.[0]?.id || null;
}

export async function uploadYoutubeShort(video: VideoRecord, accessToken: string, fetchImpl: typeof fetch = fetch) {
  if (!accessToken) return { ok: false as const, error: "No OAuth access token is stored. YouTube was not called.", quota: false };
  if (!video.filePath || !video.quality?.passed) {
    return { ok: false as const, error: "A passed video file is required. YouTube was not called.", quota: false };
  }
  const bytes = await readFile(video.filePath);
  const metadata = {
    snippet: {
      title: video.title.slice(0, 100),
      description: video.description.slice(0, 4900),
      categoryId: "27",
      tags: video.tags.slice(0, 12),
    },
    status: { privacyStatus: "private", selfDeclaredMadeForKids: false, containsSyntheticMedia: true },
  };
  const start = await fetchImpl("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
      "Content-Type": "application/json; charset=UTF-8",
      "X-Upload-Content-Type": "video/mp4",
      "X-Upload-Content-Length": String(bytes.length),
    },
    body: JSON.stringify(metadata),
  });
  const uploadUrl = start.headers.get("location");
  if (!start.ok || !uploadUrl || !allowedUploadUrl(uploadUrl)) {
    const body = (await start.json().catch(() => ({}))) as { error?: { message?: string } };
    const error = body.error?.message || "YouTube did not open an upload session.";
    return { ok: false as const, error, quota: /quota|rateLimitExceeded|uploadLimitExceeded/i.test(error) };
  }
  const put = await fetchImpl(uploadUrl, {
    method: "PUT",
    headers: { "Content-Type": "video/mp4", "Content-Length": String(bytes.length) },
    body: new Uint8Array(bytes),
  });
  const json = (await put.json().catch(() => ({}))) as { id?: string; error?: { message?: string } };
  if (!json.id) {
    const error = json.error?.message || "YouTube did not return a video id. The Short was not marked published.";
    return { ok: false as const, error, quota: /quota|rateLimitExceeded|uploadLimitExceeded/i.test(error) };
  }
  return { ok: true as const, videoId: json.id, url: `https://www.youtube.com/shorts/${json.id}` };
}
