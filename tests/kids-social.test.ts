import { mkdtempSync, rmSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { ShortsStore } from "@/lib/shorts/db";
import { openStudioDb, type StudioDb } from "@/lib/studio/db";
import { applyWorkerUpdate, startToday, stepsOf, getRun, type StudioEnv } from "@/lib/studio/engine";
import {
  disconnectFacebook,
  exchangeFacebookCode,
  facebookAuthUrl,
  facebookPageToken,
  readFacebook,
  restoreFacebookMirror,
  saveFacebookPages,
  selectFacebookPage,
  FACEBOOK_SETTING,
} from "@/lib/studio/facebook";
import { readFacebookBackup, writeFacebookBackup } from "@/lib/studio/facebook-backup";
import { studioMarketingInstruction, studioUploadInstruction } from "@/lib/studio/publish";
import { publishStudioRun, runStudioMarketing, uploadStudioFacebook } from "@/lib/studio/uploaders";
import { chapterLines, finalDescription, mentionsProphet, playlistFor, shortMeta, youtubeIdOf, canManageYoutube } from "@/lib/studio/marketing";
import { publishFinal } from "@/lib/studio/studio-runner";

const SECRET = "a-test-secret-that-is-long-enough";
const ON: StudioEnv = { youtubeConnected: true, facebookConnected: true, workerOnline: true };
const NOW = new Date("2026-12-13T06:00:00Z");
const PAGES = [
  { id: "111", name: "Some Other Page", token: "PAGE-TOKEN-OTHER" },
  { id: "222", name: "Faisal & Bunny", token: "PAGE-TOKEN-FB" },
];

let dir: string;
let store: ShortsStore;
let db: StudioDb;

beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), "social-"));
  store = ShortsStore.open(join(dir, "desk.sqlite"), SECRET);
  if (!store.listChannels().length) store.createChannel({ name: "Faisal & Bunny", niche: "kids", dailyTarget: 1 });
  db = openStudioDb(join(dir, "kids-studio.sqlite"));
});

afterEach(() => {
  db.close();
  rmSync(dir, { recursive: true, force: true });
});

function fakeFetch(routes: Array<[RegExp, (url: string, init?: RequestInit) => Response]>) {
  const calls: string[] = [];
  const impl = (async (input: string | URL | Request, init?: RequestInit) => {
    const url = String(input instanceof Request ? input.url : input);
    calls.push(url);
    const route = routes.find(([pattern]) => pattern.test(url));
    if (!route) throw new Error(`Unexpected call: ${url}`);
    return route[1](url, init);
  }) as typeof fetch;
  return { impl, calls };
}

const json = (body: unknown, status = 200, headers: Record<string, string> = {}) => new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json", ...headers } });

function madeRun() {
  const { run } = startToday(db, ON, NOW);
  for (const agent of ["voice", "animation", "quality"] as const) applyWorkerUpdate(db, ON, { runId: run!.id, agent, status: "done" }, NOW);
  return run!.id;
}

describe("facebook connection", () => {
  it("asks Facebook for page permissions and never for a password", () => {
    const url = new URL(facebookAuthUrl({ appId: "123", redirectUri: "https://desk.example/api/facebook/oauth/callback", state: "s1", version: "v23.0" }));
    expect(url.hostname).toBe("www.facebook.com");
    expect(url.searchParams.get("scope")).toBe("pages_show_list,pages_read_engagement,pages_manage_posts");
    expect(url.searchParams.get("redirect_uri")).toBe("https://desk.example/api/facebook/oauth/callback");
    expect(url.toString()).not.toMatch(/password/i);
  });

  it("exchanges the code for long-lived page tokens", async () => {
    const { impl, calls } = fakeFetch([
      [/fb_exchange_token/, () => json({ access_token: "LONG-USER" })],
      [/oauth\/access_token/, () => json({ access_token: "SHORT-USER" })],
      [/me\/accounts.*LONG-USER/, () => json({ data: PAGES.map((page) => ({ id: page.id, name: page.name, access_token: page.token })) })],
    ]);
    const result = await exchangeFacebookCode({ code: "c", appId: "1", appSecret: "2", redirectUri: "https://d/cb", fetchImpl: impl });
    expect(result.ok && result.pages).toEqual(PAGES);
    expect(calls).toHaveLength(3);
  });

  it("reports when no page was shared", async () => {
    const { impl } = fakeFetch([
      [/oauth\/access_token/, () => json({ access_token: "T" })],
      [/me\/accounts/, () => json({ data: [] })],
    ]);
    const result = await exchangeFacebookCode({ code: "c", appId: "1", appSecret: "2", redirectUri: "https://d/cb", fetchImpl: impl });
    expect(result.ok).toBe(false);
  });

  it("stores tokens encrypted, prefers the Faisal & Bunny page, and can switch and disconnect", () => {
    saveFacebookPages(store, PAGES, NOW);
    const raw = store.setting(FACEBOOK_SETTING)!;
    expect(raw).not.toContain("PAGE-TOKEN");
    expect(facebookPageToken(store)).toMatchObject({ pageId: "222", token: "PAGE-TOKEN-FB" });
    expect(selectFacebookPage(store, "111").ok).toBe(true);
    expect(facebookPageToken(store)?.token).toBe("PAGE-TOKEN-OTHER");
    disconnectFacebook(store);
    expect(facebookPageToken(store)).toBeNull();
    expect(readFacebook(store)?.status).toBe("disconnected");
  });

  it("restores from the laptop copy after Render forgets, but never over a newer record", () => {
    saveFacebookPages(store, PAGES, NOW);
    const copy = store.setting(FACEBOOK_SETTING)!;
    writeFacebookBackup(dir, null, copy);
    expect(readFacebookBackup(dir)?.pageId).toBe("222");

    const fresh = ShortsStore.open(join(dir, "fresh.sqlite"), SECRET);
    expect(restoreFacebookMirror(fresh, readFacebookBackup(dir))).toBe(true);
    expect(facebookPageToken(fresh)?.token).toBe("PAGE-TOKEN-FB");

    disconnectFacebook(fresh, new Date(NOW.getTime() + 1000));
    expect(restoreFacebookMirror(fresh, copy)).toBe(false);
    expect(facebookPageToken(fresh)).toBeNull();

    const otherSecret = ShortsStore.open(join(dir, "other.sqlite"), "another-secret-also-long-enough");
    expect(restoreFacebookMirror(otherSecret, copy)).toBe(false);
  });
});

describe("studio uploads", () => {
  it("refuses before the quality check, while uploads are locked, and when not connected", async () => {
    const { run } = startToday(db, ON, NOW);
    expect((await studioUploadInstruction(db, store, { runId: run!.id, platform: "facebook" }, ON, NOW)).upload).toBe(false);
    applyWorkerUpdate(db, ON, { runId: run!.id, agent: "quality", status: "done" }, NOW);
    const locked = await studioUploadInstruction(db, store, { runId: run!.id, platform: "facebook" }, ON, NOW);
    expect(locked).toMatchObject({ upload: false, message: expect.stringContaining("ARM UPLOADS") });
    store.setSetting("upload_armed", "true");
    const missing = await studioUploadInstruction(db, store, { runId: run!.id, platform: "facebook" }, ON, NOW);
    expect(missing).toMatchObject({ upload: false, message: "Facebook is not connected." });
    expect(stepsOf(db, run!.id).find((step) => step.agent === "facebook")?.status).toBe("blocked");
  });

  it("hands out YouTube as public, made for kids and synthetic, and Facebook with the page token", async () => {
    const runId = madeRun();
    store.setSetting("upload_armed", "true");
    const channel = store.listChannels()[0];
    store.saveToken(channel.id, { accessToken: "YT-ACCESS", refreshToken: "YT-REFRESH", expiry: new Date(NOW.getTime() + 3600e3).toISOString(), scope: "youtube" }, NOW);
    saveFacebookPages(store, PAGES, NOW);
    const yt = await studioUploadInstruction(db, store, { runId, platform: "youtube" }, ON, NOW);
    expect(yt).toMatchObject({ upload: true, accessToken: "YT-ACCESS", video: { privacyStatus: "public", selfDeclaredMadeForKids: true, containsSyntheticMedia: true } });
    const fb = await studioUploadInstruction(db, store, { runId, platform: "facebook" }, ON, NOW);
    expect(fb).toMatchObject({ upload: true, pageId: "222", accessToken: "PAGE-TOKEN-FB" });
  });

  it("uploads to the Facebook Page and returns the video link", async () => {
    const file = join(dir, "video.mp4");
    writeFileSync(file, Buffer.from("fake mp4"));
    let sent: FormData | null = null;
    const { impl } = fakeFetch([[/graph-video\.facebook\.com\/v23\.0\/222\/videos/, (_url, init) => ((sent = init?.body as FormData), json({ id: "999" }))]]);
    const result = await uploadStudioFacebook({ file, pageId: "222", accessToken: "PAGE-TOKEN-FB", graphVersion: "v23.0", video: { title: "T", description: "D" }, fetchImpl: impl });
    expect(result).toMatchObject({ ok: true, url: "https://www.facebook.com/222/videos/999" });
    expect(sent!.get("title")).toBe("T");
    expect(sent!.get("source")).toBeInstanceOf(Blob);
  });

  it("publishes a finished run to both platforms and the run becomes published", async () => {
    const runId = madeRun();
    store.setSetting("upload_armed", "true");
    const channel = store.listChannels()[0];
    store.saveToken(channel.id, { accessToken: "YT-ACCESS", refreshToken: "R", expiry: new Date(NOW.getTime() + 3600e3).toISOString(), scope: "youtube" }, NOW);
    saveFacebookPages(store, PAGES, NOW);
    const file = join(dir, "video.mp4");
    writeFileSync(file, Buffer.from("fake mp4"));
    const reports: Array<{ agent: string; status: "done" | "failed"; url?: string; message: string }> = [];
    const desk = (async (input: string | URL | Request, init?: RequestInit) => {
      const url = String(input);
      if (url.endsWith("/api/studio/worker/upload")) {
        const body = JSON.parse(String(init?.body));
        return json(await studioUploadInstruction(db, store, body, ON, NOW));
      }
      if (url.endsWith("/api/studio/worker/report")) {
        const body = JSON.parse(String(init?.body));
        reports.push(body);
        applyWorkerUpdate(db, ON, body, NOW);
        return json({ ok: true });
      }
      if (url.startsWith("https://www.googleapis.com/upload/youtube/v3/videos")) return json({}, 200, { location: "https://www.googleapis.com/upload/session/1" });
      if (url === "https://www.googleapis.com/upload/session/1") return json({ id: "yt123", status: { privacyStatus: "public" } });
      if (url.includes("graph-video.facebook.com")) return json({ id: "fb456" });
      throw new Error(`Unexpected call: ${url}`);
    }) as typeof fetch;
    const results = await publishStudioRun({ deskUrl: "https://desk.example", headers: {}, runId, videoFile: file, fetchImpl: desk });
    expect(results.map((item) => item.ok)).toEqual([true, true]);
    expect(reports.map((item) => item.url)).toEqual(["https://www.youtube.com/watch?v=yt123", "https://www.facebook.com/222/videos/fb456"]);
    expect(JSON.stringify(reports)).not.toContain("PAGE-TOKEN");
    expect(getRun(db, runId)?.status).toBe("published");
  });
});

describe("facebook connect messages", () => {
  it("keeps the last connect result for the Social tab", async () => {
    const { recordFacebookAttempt, lastFacebookAttempt } = await import("@/lib/studio/facebook");
    expect(lastFacebookAttempt(store)).toBeNull();
    recordFacebookAttempt(store, false, "Facebook said: Invalid Scopes", NOW);
    expect(lastFacebookAttempt(store)).toEqual({ ok: false, message: "Facebook said: Invalid Scopes", at: NOW.toISOString() });
  });
});

describe("marketing agent", () => {
  const META = { title: "Count to Ten | Faisal & Bunny", description: "Learn to count!\n\nChapters:\n0:00 Old\n1:00 Planned\n\n#kidslearning #faisalandbunny", tags: ["counting"], hashtags: ["#kidslearning", "#faisalandbunny"] };
  const FULL = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube";

  it("writes real chapters and links, and drops the old planned chapters", () => {
    expect(chapterLines([{ at: 0, name: "Hello" }, { at: 75.4, name: "Song" }, { at: 3725, name: "End" }])).toEqual(["0:00 Hello", "1:15 Song", "1:02:05 End"]);
    const text = finalDescription(META, { chapters: [{ at: 0, name: "Hello friends" }, { at: 60, name: "Let's learn" }, { at: 300, name: "Sing along" }], playlistUrl: "https://www.youtube.com/playlist?list=PL1", shortUrl: "https://www.youtube.com/shorts/s1" });
    expect(text).not.toContain("0:00 Old");
    expect(text).toContain("0:00 Hello friends\n1:00 Let's learn\n5:00 Sing along");
    expect(text).toContain("https://www.youtube.com/playlist?list=PL1");
    expect(text).toContain("https://www.youtube.com/shorts/s1");
    expect(text.endsWith("#kidslearning #faisalandbunny")).toBe(true);
    expect(playlistFor({ category: "Numbers and Counting" }).title).toBe("Numbers and Counting | Faisal & Bunny Learning Cartoons");
    const short = shortMeta({ title: "Count to Ten", friend: "Bunny the Rabbit" }, META, "https://www.youtube.com/watch?v=v1");
    expect(short.title.length).toBeLessThanOrEqual(100);
    expect(short.title).toContain("#shorts");
    expect(short.description).toContain("https://www.youtube.com/watch?v=v1");
    expect(youtubeIdOf("https://www.youtube.com/watch?v=abc")).toBe("abc");
    expect(youtubeIdOf("https://youtu.be/xyz")).toBe("xyz");
    expect(canManageYoutube("https://www.googleapis.com/auth/youtube.upload")).toBe(false);
    expect(canManageYoutube(FULL)).toBe(true);
  });

  it("never names a Prophet: no topic or lesson does, and the Short filter catches the names", async () => {
    const { TOPICS } = await import("@/lib/studio/topics");
    const { lessonFor } = await import("@/lib/studio/lessons");
    const bad = TOPICS.filter((topic) => mentionsProphet([topic.title, topic.learn, JSON.stringify(lessonFor(topic.no) || {})])).map((topic) => topic.no);
    expect(bad).toEqual([]);
    expect(mentionsProphet(["Prophet Musa"])).toBe(true);
    expect(mentionsProphet(["Eid Milad un Nabi"])).toBe(true);
    expect(mentionsProphet(["Quaid-e-Azam Muhammad Ali Jinnah", "Allama Muhammad Iqbal"])).toBe(false);
  });

  it("waits for the YouTube upload, asks to reconnect without the full permission, then hands out the work", async () => {
    const runId = madeRun();
    store.setSetting("upload_armed", "true");
    const channel = store.listChannels()[0];
    const input = { runId, chapters: [{ at: 0, name: "Hello friends" }], short: true };
    expect(await studioMarketingInstruction(db, store, input, ON, NOW)).toMatchObject({ marketing: false, message: expect.stringContaining("waits for the YouTube upload") });
    applyWorkerUpdate(db, ON, { runId, agent: "youtube", status: "done", url: "https://www.youtube.com/watch?v=yt123" }, NOW);
    store.saveToken(channel.id, { accessToken: "YT-ACCESS", refreshToken: "R", expiry: new Date(NOW.getTime() + 3600e3).toISOString(), scope: "https://www.googleapis.com/auth/youtube.upload" }, NOW);
    expect(await studioMarketingInstruction(db, store, input, ON, NOW)).toMatchObject({ marketing: false, message: expect.stringContaining("Reconnect YouTube once") });
    expect(stepsOf(db, runId).find((step) => step.agent === "marketing")?.status).toBe("blocked");
    store.saveToken(channel.id, { accessToken: "YT-ACCESS", refreshToken: "R", expiry: new Date(NOW.getTime() + 3600e3).toISOString(), scope: FULL }, NOW);
    const job = await studioMarketingInstruction(db, store, input, ON, NOW);
    expect(job).toMatchObject({ marketing: true, accessToken: "YT-ACCESS", videoId: "yt123", short: { title: expect.stringContaining("#shorts") } });
    expect(stepsOf(db, runId).find((step) => step.agent === "marketing")?.status).toBe("active");
  });

  it("makes the playlist, uploads the Short and rewrites the description once, even when run again", async () => {
    const short = join(dir, "short.mp4");
    writeFileSync(short, Buffer.from("fake short"));
    const counts: Record<string, number> = {};
    let described = "";
    const hit = (name: string) => (counts[name] = (counts[name] || 0) + 1);
    const { impl } = fakeFetch([
      [/youtube\/v3\/playlists\?part=snippet&mine=true/, () => (hit("list"), json({ items: [{ id: "PLold", snippet: { title: "Something else" } }] }))],
      [/youtube\/v3\/playlists\?part=snippet,status/, () => (hit("create"), json({ id: "PLnew" }))],
      [/youtube\/v3\/playlistItems/, () => (hit("add"), json({ id: "item1" }))],
      [/upload\/youtube\/v3\/videos/, () => (hit("upload"), json({}, 200, { location: "https://www.googleapis.com/upload/session/s" }))],
      [/upload\/session\/s/, () => json({ id: "short1", status: { privacyStatus: "public" } })],
      [/youtube\/v3\/videos\?part=snippet/, (_url, init) => (hit("update"), (described = JSON.parse(String(init?.body)).snippet.description), json({ id: "yt123" }))],
    ]);
    const instruction = {
      marketing: true as const,
      accessToken: "YT",
      videoId: "yt123",
      videoUrl: "https://www.youtube.com/watch?v=yt123",
      video: { ...META, categoryId: "27" },
      playlist: playlistFor({ category: "Numbers and Counting" }),
      short: shortMeta({ title: "Count to Ten", friend: "Bunny the Rabbit" }, META, "https://www.youtube.com/watch?v=yt123"),
      chapters: [{ at: 0, name: "Hello friends" }, { at: 60, name: "Let's learn" }, { at: 300, name: "Sing along" }],
    };
    const first = await runStudioMarketing({ instruction, runDir: dir, shortFile: short, fetchImpl: impl });
    expect(first).toMatchObject({ ok: true, url: "https://www.youtube.com/shorts/short1", playlistUrl: "https://www.youtube.com/playlist?list=PLnew" });
    expect(described).toContain("5:00 Sing along");
    expect(described).toContain("https://www.youtube.com/shorts/short1");
    const again = await runStudioMarketing({ instruction, runDir: dir, shortFile: short, fetchImpl: impl });
    expect(again.ok).toBe(true);
    expect(counts).toEqual({ list: 1, create: 1, add: 1, upload: 1, update: 1 });
  });

  it("publishes after both uploads, and waits a few tries for marketing", () => {
    const up = [
      { platform: "youtube" as const, ok: true, message: "ok" },
      { platform: "facebook" as const, ok: true, message: "ok" },
    ];
    expect(publishFinal(up)).toBe(true);
    const failed = [...up, { platform: "marketing" as const, ok: false, message: "Reconnect YouTube once" }];
    expect(publishFinal(failed, 1)).toBe(false);
    expect(publishFinal(failed, 6)).toBe(true);
    expect(publishFinal([...up, { platform: "marketing" as const, ok: true, message: "ok" }])).toBe(true);
    expect(publishFinal([{ platform: "youtube" as const, ok: false, message: "quota" }, up[1]])).toBe(false);
  });
});
