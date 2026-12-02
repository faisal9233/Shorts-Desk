import { mkdtempSync, rmSync, statSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { POST } from "../src/app/api/worker/heartbeat/route";
import { ShortsStore } from "../src/lib/shorts/db";
import { readOauthBackup, writeOauthBackup } from "../src/lib/shorts/oauth-backup";
import { getStore, resetStoreForTests } from "../src/lib/shorts/runtime";
import { workerLink } from "../src/lib/shorts/worker-link";

const secret = "oauth-persist-secret";
const refresh = "refresh-token-not-for-logs";
const worker = "desk-worker-token-ok";
const dirs: string[] = [];

function tempDir() {
  const dir = mkdtempSync(join(tmpdir(), "shorts-oauth-"));
  dirs.push(dir);
  return dir;
}

afterEach(() => {
  resetStoreForTests();
  delete process.env.SHORTS_DB_PATH;
  delete process.env.TOKEN_SECRET;
  delete process.env.WORKER_TOKEN;
  while (dirs.length) rmSync(dirs.pop() || "", { recursive: true, force: true });
});

describe("YouTube connection persistence", () => {
  it("keeps the refresh token and channel id across a restart of the same database", () => {
    const dir = tempDir();
    const path = join(dir, "desk.sqlite");
    const first = ShortsStore.open(path, secret);
    const created = first.createChannel({ name: "Pilot explainers", niche: "careful explanations" });
    if (!created.ok) throw new Error(created.reason);
    first.setConnection(created.channel.id, "connected", "UC-everyday-why");
    first.saveToken(created.channel.id, { accessToken: "access-token-value", refreshToken: refresh, expiry: "2026-12-03T00:00:00.000Z", scope: "youtube" });
    first.close();

    const second = ShortsStore.open(path, secret);
    expect(second.getChannel(created.channel.id)?.youtubeChannelId).toBe("UC-everyday-why");
    expect(second.readToken(created.channel.id)?.refreshToken).toBe(refresh);
    expect(second.uploadArmed()).toBe(false);
    second.close();
  });

  it("restores an encrypted token onto a fresh database without replacing a different channel", () => {
    const dir = tempDir();
    const original = ShortsStore.open(join(dir, "original.sqlite"), secret);
    const created = original.createChannel({ name: "Pilot explainers", niche: "careful explanations" });
    if (!created.ok) throw new Error(created.reason);
    original.setConnection(created.channel.id, "connected", "UC-everyday-why");
    original.saveToken(created.channel.id, { accessToken: "access-token-value", refreshToken: refresh, expiry: "2026-12-03T00:00:00.000Z", scope: "youtube" });
    const mirror = original.listTokenMirrors();
    expect(mirror).toHaveLength(1);
    expect(JSON.stringify(mirror)).not.toContain(refresh);
    expect(JSON.stringify(mirror)).not.toContain("access-token-value");
    const blocked = original.restoreTokenMirror({
      ...mirror[0],
      deskChannelId: "different-desk-channel",
      youtubeChannelId: "UC-other-channel",
      updatedAt: "2099-01-01T00:00:00.000Z",
    });
    expect(blocked.restored).toBe(false);
    expect(blocked.reason).not.toContain(refresh);
    expect(original.getChannel(created.channel.id)?.youtubeChannelId).toBe("UC-everyday-why");
    expect(original.readToken(created.channel.id)?.refreshToken).toBe(refresh);
    original.close();

    writeOauthBackup(dir, mirror);
    expect(statSync(join(dir, "data", "oauth-backup.json")).mode & 0o777).toBe(0o600);
    expect(readOauthBackup(dir)[0]?.payload).toBe(mirror[0]?.payload);
    expect(JSON.stringify(readOauthBackup(dir))).not.toContain(refresh);

    const wiped = ShortsStore.open(join(dir, "wiped.sqlite"), secret);
    const seeded = wiped.createChannel({ name: "Pilot explainers", niche: "careful explanations", dailyTarget: 3 });
    if (!seeded.ok) throw new Error(seeded.reason);
    const restored = wiped.restoreTokenMirror(mirror[0]);
    expect(restored.restored).toBe(true);
    const channel = wiped.listChannels()[0];
    expect(channel?.youtubeChannelId).toBe("UC-everyday-why");
    expect(channel?.dailyTarget).toBe(3);
    const raised = wiped.restoreTokenMirror({ ...mirror[0], dailyTarget: 6 });
    expect(raised.restored).toBe(false);
    expect(wiped.getChannel(channel?.id || "")?.dailyTarget).toBe(3);
    expect(wiped.readToken(channel?.id || "")?.refreshToken).toBe(refresh);
    expect(wiped.uploadArmed()).toBe(false);
    const second = wiped.restoreTokenMirror({ ...mirror[0], youtubeChannelId: "UC-other-channel", updatedAt: "2099-01-01T00:00:00.000Z" });
    expect(second.restored).toBe(false);
    expect(wiped.getChannel(channel?.id || "")?.youtubeChannelId).toBe("UC-everyday-why");
    wiped.close();

    const chosen = ShortsStore.open(join(dir, "chosen.sqlite"), secret);
    const pilot = chosen.createChannel({ name: "Pilot explainers", niche: "careful explanations", dailyTarget: 3 });
    if (!pilot.ok) throw new Error(pilot.reason);
    const restoredTarget = chosen.restoreTokenMirror({ ...mirror[0], deskChannelId: "another-desk-channel", dailyTarget: 6 });
    expect(restoredTarget.restored).toBe(true);
    expect(chosen.listChannels()[0]?.dailyTarget).toBe(6);
    expect(chosen.listChannels()[0]?.youtubeChannelId).toBe("UC-everyday-why");
    expect(chosen.uploadArmed()).toBe(false);
    chosen.close();
  });

  it("restores the connection from a worker heartbeat and leaves the worker online", async () => {
    const sourceDir = tempDir();
    const source = ShortsStore.open(join(sourceDir, "source.sqlite"), secret);
    const created = source.createChannel({ name: "Pilot explainers", niche: "careful explanations" });
    if (!created.ok) throw new Error(created.reason);
    source.setConnection(created.channel.id, "connected", "UC-everyday-why");
    source.saveToken(created.channel.id, { accessToken: "access-token-value", refreshToken: refresh, expiry: "2026-12-03T00:00:00.000Z", scope: "youtube" });
    const backup = source.listTokenMirrors();
    source.close();

    const hosted = tempDir();
    process.env.SHORTS_DB_PATH = join(hosted, "hosted.sqlite");
    process.env.TOKEN_SECRET = secret;
    process.env.WORKER_TOKEN = worker;
    resetStoreForTests();
    const response = await POST(new Request("https://shorts-desk.example/api/worker/heartbeat", {
      method: "POST",
      headers: { authorization: `Bearer ${worker}`, "content-type": "application/json" },
      body: JSON.stringify({ label: "laptop", ffmpeg: true, espeak: true, oauthBackup: backup }),
    }));
    const text = await response.text();
    expect(response.status).toBe(200);
    expect(text).not.toContain(refresh);
    expect(text).not.toContain("access-token-value");
    const body = JSON.parse(text) as { ok: boolean; dailyTarget: number; oauthMirror: Array<{ youtubeChannelId: string | null }> };
    expect(body.ok).toBe(true);
    expect(body.dailyTarget).toBe(3);
    expect(body.oauthMirror[0]?.youtubeChannelId).toBe("UC-everyday-why");
    const store = getStore();
    expect(workerLink(store.setting("worker_last_seen") || null).state).toBe("online");
    expect(store.listChannels()[0]?.youtubeChannelId).toBe("UC-everyday-why");
    expect(store.readToken(store.listChannels()[0]?.id || "")?.refreshToken).toBe(refresh);
    expect(store.uploadArmed()).toBe(false);

    const again = await POST(new Request("https://shorts-desk.example/api/worker/heartbeat", {
      method: "POST",
      headers: { authorization: `Bearer ${worker}`, "content-type": "application/json" },
      body: JSON.stringify({
        label: "laptop",
        ffmpeg: true,
        espeak: true,
        oauthBackup: [{ ...backup[0], youtubeChannelId: "UC-other-channel", updatedAt: "2099-01-01T00:00:00.000Z" }],
      }),
    }));
    expect(again.status).toBe(200);
    expect(store.getChannel(store.listChannels()[0]?.id || "")?.youtubeChannelId).toBe("UC-everyday-why");
    expect(store.readToken(store.listChannels()[0]?.id || "")?.refreshToken).toBe(refresh);
  });
});
