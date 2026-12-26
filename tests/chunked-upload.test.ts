import { mkdtempSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { describe, expect, it } from "vitest";
import { UPLOAD_CHUNK, networkMessage, uploadStudioFacebook, uploadStudioYoutube } from "@/lib/studio/uploaders";

const json = (body: unknown, status = 200, headers: Record<string, string> = {}) => new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json", ...headers } });
const SIZE = UPLOAD_CHUNK * 2 + 1234;

function bigFile() {
  const file = join(mkdtempSync(join(tmpdir(), "chunk-")), "video.mp4");
  writeFileSync(file, Buffer.alloc(SIZE, 7));
  return file;
}

describe("uploads in pieces", () => {
  it("sends a long YouTube video in pieces and picks up after a dropped piece", async () => {
    let received = 0;
    let dropped = false;
    const ranges: string[] = [];
    const impl = (async (input: string | URL | Request, init?: RequestInit) => {
      const url = String(input);
      if (url.includes("/upload/youtube/v3/videos")) return json({}, 200, { location: "https://www.googleapis.com/upload/session/9" });
      const range = new Headers(init?.headers).get("content-range") || "";
      ranges.push(range);
      if (range.startsWith("bytes */")) return new Response(null, { status: 308, headers: received ? { range: `bytes=0-${received - 1}` } : {} });
      if (range.startsWith(`bytes ${UPLOAD_CHUNK}-`) && !dropped) {
        dropped = true;
        throw Object.assign(new TypeError("fetch failed"), { cause: { code: "ECONNRESET" } });
      }
      const [from, to] = range.slice(6).split("/")[0].split("-").map(Number);
      expect(from).toBe(received);
      received = to + 1;
      return received < SIZE ? new Response(null, { status: 308, headers: { range: `bytes=0-${to}` } }) : json({ id: "big1", status: { privacyStatus: "public" } });
    }) as typeof fetch;
    const result = await uploadStudioYoutube({ file: bigFile(), accessToken: "T", video: { title: "A", description: "B", tags: [], categoryId: "27", privacyStatus: "public", selfDeclaredMadeForKids: false, containsSyntheticMedia: true, defaultLanguage: "ur" }, fetchImpl: impl, retryWaitMs: 1 });
    expect(result).toMatchObject({ ok: true, url: "https://www.youtube.com/watch?v=big1" });
    expect(received).toBe(SIZE);
    expect(ranges.filter((r) => r.startsWith("bytes */"))).toHaveLength(1);
  });

  it("sends a long Facebook video with start, transfer and finish", async () => {
    const phases: string[] = [];
    let got = 0;
    const impl = (async (_input: string | URL | Request, init?: RequestInit) => {
      const form = init?.body as FormData;
      const phase = String(form.get("upload_phase"));
      phases.push(phase);
      if (phase === "start") return json({ video_id: "v77", upload_session_id: "s1", start_offset: "0", end_offset: String(UPLOAD_CHUNK) });
      if (phase === "transfer") {
        got += (form.get("video_file_chunk") as Blob).size;
        const next = Math.min(got + UPLOAD_CHUNK, SIZE);
        return json({ start_offset: String(got), end_offset: String(got >= SIZE ? got : next) });
      }
      expect(form.get("title")).toBe("T");
      return json({ success: true });
    }) as typeof fetch;
    const result = await uploadStudioFacebook({ file: bigFile(), pageId: "222", accessToken: "P", graphVersion: "v23.0", video: { title: "T", description: "D" }, fetchImpl: impl, retryWaitMs: 1 });
    expect(result).toMatchObject({ ok: true, url: "https://www.facebook.com/222/videos/v77" });
    expect(got).toBe(SIZE);
    expect(phases[0]).toBe("start");
    expect(phases.at(-1)).toBe("finish");
  });

  it("says why a network call failed instead of only fetch failed", () => {
    const message = networkMessage(Object.assign(new TypeError("fetch failed"), { cause: { code: "UND_ERR_HEADERS_TIMEOUT", message: "Headers Timeout Error" } }), "x");
    expect(message).toContain("lost the connection");
    expect(message).toContain("UND_ERR_HEADERS_TIMEOUT");
  });
});
