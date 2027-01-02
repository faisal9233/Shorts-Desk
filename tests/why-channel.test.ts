import { mkdtempSync, rmSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { ShortsStore } from "@/lib/shorts/db";
import { checkConnectedChannel, ensureWhyChannel, kidsChannel, routeMirror, uploadRefusal, WHY_CHANNEL_NAME, whyFacebookPageId, whyYoutubeId } from "@/lib/why/channel";
import { saveFacebookPages, facebookPageToken, whyFacebookPage } from "@/lib/studio/facebook";

const SECRET = "a-test-secret-that-is-long-enough";
const NAMES = ["DUNYA_KI_SAIR_YOUTUBE_CHANNEL_ID", "DUNYA_KI_SAIR_FACEBOOK_PAGE_ID", "EVERYDAY_WHY_YOUTUBE_CHANNEL_ID", "EVERYDAY_WHY_FACEBOOK_PAGE_ID", "KIDS_YOUTUBE_CHANNEL_ID"];
const saved = Object.fromEntries(NAMES.map((name) => [name, process.env[name]]));
let dir: string;
let store: ShortsStore;

beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), "why-"));
  store = ShortsStore.open(join(dir, "desk.sqlite"), SECRET);
  store.createChannel({ name: "Pilot explainers", niche: "kids", dailyTarget: 1 });
  process.env.DUNYA_KI_SAIR_YOUTUBE_CHANNEL_ID = "UCwhy";
  process.env.KIDS_YOUTUBE_CHANNEL_ID = "UCkids";
  process.env.DUNYA_KI_SAIR_FACEBOOK_PAGE_ID = "333";
});

afterEach(() => {
  for (const name of NAMES) {
    if (saved[name] === undefined) delete process.env[name];
    else process.env[name] = saved[name];
  }
  rmSync(dir, { recursive: true, force: true });
});

const token = { accessToken: "A", refreshToken: "R", expiry: new Date(Date.now() + 3600e3).toISOString(), scope: "https://www.googleapis.com/auth/youtube" };

describe("Dunya Ki Sair channel", () => {
  it("reads DUNYA_KI_SAIR_* on Render, and the earlier EVERYDAY_WHY_* names if only those are set", () => {
    expect(whyYoutubeId()).toBe("UCwhy");
    expect(whyFacebookPageId()).toBe("333");
    delete process.env.DUNYA_KI_SAIR_YOUTUBE_CHANNEL_ID;
    delete process.env.DUNYA_KI_SAIR_FACEBOOK_PAGE_ID;
    process.env.EVERYDAY_WHY_YOUTUBE_CHANNEL_ID = "UCold";
    process.env.EVERYDAY_WHY_FACEBOOK_PAGE_ID = "444";
    expect(whyYoutubeId()).toBe("UCold");
    expect(whyFacebookPageId()).toBe("444");
  });

  it("has its own record and never becomes the kids channel", () => {
    const why = ensureWhyChannel(store);
    expect(why.name).toBe(WHY_CHANNEL_NAME);
    expect(why.activation).not.toBe("pilot");
    expect(ensureWhyChannel(store).id).toBe(why.id);
    expect(kidsChannel(store)?.name).toBe("Pilot explainers");
  });

  it("keeps only the channel written on Render, for each studio", () => {
    const why = ensureWhyChannel(store);
    const kids = kidsChannel(store)!;
    expect(checkConnectedChannel(store, why.id, "UCwhy").ok).toBe(true);
    expect(checkConnectedChannel(store, why.id, "UCkids")).toMatchObject({ ok: false });
    expect(checkConnectedChannel(store, why.id, "UCother")).toMatchObject({ ok: false, message: expect.stringContaining("UCwhy") });
    expect(checkConnectedChannel(store, kids.id, "UCwhy")).toMatchObject({ ok: false });
    expect(checkConnectedChannel(store, kids.id, "UCkids").ok).toBe(true);
    expect(checkConnectedChannel(store, why.id, null).ok).toBe(false);
  });

  it("refuses an upload when a record holds the other studio's channel", () => {
    const why = ensureWhyChannel(store);
    const kids = kidsChannel(store)!;
    store.saveToken(kids.id, token);
    store.setConnection(kids.id, "connected", "UCwhy");
    expect(uploadRefusal(store, kids.id)).toMatch(/other channel/);
    store.setConnection(why.id, "connected", "UCwhy");
    expect(uploadRefusal(store, why.id)).toBeNull();
    store.dropToken(kids.id);
    expect(store.hasToken(kids.id)).toBe(false);
  });

  it("brings a saved Dunya Ki Sair connection back to its own record after Render restarts", () => {
    const why = ensureWhyChannel(store);
    store.saveToken(why.id, token);
    store.setConnection(why.id, "connected", "UCwhy");
    const mirror = store.listTokenMirrors().find((item) => item.deskChannelName === WHY_CHANNEL_NAME)!;
    // A fresh desk: new ids, the kids pilot has no channel yet.
    const fresh = ShortsStore.open(join(dir, "fresh.sqlite"), SECRET);
    fresh.createChannel({ name: "Pilot explainers", niche: "kids", dailyTarget: 1 });
    const routed = routeMirror(fresh, mirror)!;
    expect(fresh.restoreTokenMirror(routed).restored).toBe(true);
    expect(fresh.hasToken(kidsChannel(fresh)!.id)).toBe(false);
    expect(fresh.listChannels().find((item) => item.name === WHY_CHANNEL_NAME)?.youtubeChannelId).toBe("UCwhy");
    expect(routeMirror(fresh, { ...mirror, youtubeChannelId: "UCkids" })).toBeNull();
  });

  it("never posts Faisal & Bunny videos to the Dunya Ki Sair Page", () => {
    saveFacebookPages(store, [
      { id: "333", name: "Dunya Ki Sair", token: "WHY-TOKEN" },
      { id: "222", name: "Faisal & Bunny", token: "FB-TOKEN" },
    ]);
    expect(facebookPageToken(store)?.pageId).toBe("222");
    expect(whyFacebookPage(store)?.token).toBe("WHY-TOKEN");
    saveFacebookPages(store, [{ id: "333", name: "Dunya Ki Sair", token: "WHY-TOKEN" }]);
    expect(facebookPageToken(store)).toBeNull();
  });

  it("finds the Dunya Ki Sair Page by its name when Facebook gives it another id", () => {
    saveFacebookPages(store, [
      { id: "999", name: "Dunya Ki Sair", token: "WHY-TOKEN" },
      { id: "222", name: "Faisal & Bunny", token: "FB-TOKEN" },
    ]);
    expect(whyFacebookPage(store)?.pageId).toBe("999");
    expect(facebookPageToken(store)?.pageId).toBe("222");
  });
});
