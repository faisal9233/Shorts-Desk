import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { afterEach, describe, expect, it } from "vitest";
import { POST as heartbeat } from "../src/app/api/worker/heartbeat/route";
import { ShortsStore } from "../src/lib/shorts/db";
import { ensureWindowsStudio } from "../src/lib/shorts/ensure-studio";
import { getStore, resetStoreForTests } from "../src/lib/shorts/runtime";
import { healthFromTools, hostedToolHealth } from "../src/lib/shorts/system";
import { BLENDER_53, inspectStudioTools, LESSAC_ID, lessacInstalled } from "../src/lib/shorts/studio-tools";

const roots: string[] = [];

afterEach(() => {
  resetStoreForTests();
  delete process.env.SHORTS_DB_PATH;
  delete process.env.TOKEN_SECRET;
  delete process.env.WORKER_TOKEN;
  delete process.env.SHORTS_PIPER;
  delete process.env.SHORTS_BLENDER;
  delete process.env.SHORTS_VOICE_DIR;
});

describe("local studio tools", () => {
  it("accepts Piper Lessac and Blender 5.3 only when the files are the real ones", () => {
    const root = tempRoot();
    const piper = join(root, "piper-bin");
    writeFileSync(piper, "#!/bin/sh\necho piper 1.2.0\n");
    chmodSync(piper, 0o755);
    const blender = join(root, "Blender 5.3", "blender.exe");
    mkdirSync(join(root, "Blender 5.3"), { recursive: true });
    writeFileSync(blender, "blender-5.3");
    const older = join(root, "Blender 4.2", "blender.exe");
    mkdirSync(join(root, "Blender 4.2"), { recursive: true });
    writeFileSync(older, "blender-4.2");
    writeFileSync(join(root, "data", "voices", `${LESSAC_ID}.onnx`), "x".repeat(32));
    writeFileSync(join(root, "data", "voices", `${LESSAC_ID}.onnx.json`), "{\"dataset\":\"lessac\"}");
    const env = { SHORTS_PIPER: piper, SHORTS_BLENDER: blender };
    expect(lessacInstalled(root, 32)).toBe(true);
    expect(lessacInstalled(root)).toBe(false);
    const ready = inspectStudioTools(root, env, 32);
    expect(ready.piperReady).toBe(true);
    expect(ready.voiceId).toBe(LESSAC_ID);
    expect(ready.blenderPath).toBe(blender);
    const wrongVoice = inspectStudioTools(root, env);
    expect(wrongVoice.piperReady).toBe(false);
    const wrongBlender = inspectStudioTools(root, { SHORTS_PIPER: piper, SHORTS_BLENDER: older }, 32);
    expect(wrongBlender.blender).toBe(false);
    expect(BLENDER_53).toContain("Blender 5.3");
  });

  it("stays degraded until FFmpeg, ffprobe, Piper Lessac, and Blender 5.3 are all reported", () => {
    const missing = hostedToolHealth({
      ffmpeg: "true",
      ffprobe: "true",
      piper: "false",
      piperVoice: null,
      piperDetail: "Piper was not found.",
      blender: "false",
      blenderPath: null,
      espeak: "false",
      espeakDetail: "Not used.",
    });
    expect(healthFromTools(missing).agentHealth).toBe("degraded");
    expect(healthFromTools(missing).workerStatus).toBe("missing required local tools");
    expect(missing.find((tool) => tool.name === "espeak-ng")?.required).toBe(false);
    const ready = hostedToolHealth({
      ffmpeg: "true",
      ffprobe: "true",
      piper: "true",
      piperVoice: LESSAC_ID,
      piperDetail: "Lessac",
      blender: "true",
      blenderPath: BLENDER_53,
      espeak: "false",
      espeakDetail: null,
    });
    expect(healthFromTools(ready)).toEqual({ agentHealth: "ready", workerStatus: "local tools available" });
    const male = hostedToolHealth({
      ffmpeg: "true",
      ffprobe: "true",
      piper: "true",
      piperVoice: "en_US-ryan-medium",
      piperDetail: null,
      blender: "true",
      blenderPath: BLENDER_53,
      espeak: "true",
      espeakDetail: null,
    });
    expect(healthFromTools(male).agentHealth).toBe("degraded");
  });

  it("stores the laptop tool report and leaves queued jobs, the database, and uploads untouched", async () => {
    const dir = mkdtempSync(join(tmpdir(), "shorts-studio-heartbeat-"));
    const database = join(dir, "desk.sqlite");
    process.env.SHORTS_DB_PATH = database;
    process.env.TOKEN_SECRET = "studio-tool-secret";
    process.env.WORKER_TOKEN = "desk-worker-token-ok";
    const store = getStore();
    const created = store.createChannel({ name: "Everyday Why", niche: "science", dailyTarget: 3 });
    if (!created.ok) throw new Error(created.reason);
    const topicIds = Array.from({ length: 13 }, (_, index) =>
      store.addTopic({ channelId: created.channel.id, topic: `queued lesson ${index}`, sourceNotes: "Kept on purpose." }),
    );
    writeFileSync(join(dir, "desk.sqlite-copy-marker"), "keep");
    const response = await heartbeat(new Request("https://shorts-desk.example/api/worker/heartbeat", {
      method: "POST",
      headers: { authorization: "Bearer desk-worker-token-ok", "content-type": "application/json" },
      body: JSON.stringify({
        label: "windows-laptop",
        ffmpeg: true,
        ffprobe: true,
        piper: true,
        piperVoice: LESSAC_ID,
        piperDetail: "Piper with en_US-lessac-medium.",
        blender: true,
        blenderPath: BLENDER_53,
        espeak: false,
      }),
    }));
    expect(response.status).toBe(200);
    expect(store.setting("worker_piper")).toBe("true");
    expect(store.setting("worker_piper_voice")).toBe(LESSAC_ID);
    expect(store.setting("worker_blender")).toBe("true");
    expect(store.setting("worker_ffprobe")).toBe("true");
    expect(store.setting("worker_espeak")).toBe("false");
    expect(store.uploadArmed()).toBe(false);
    expect(store.listTopics().map((topic) => topic.id).sort()).toEqual([...topicIds].sort());
    expect(store.listTopics().every((topic) => topic.status === "pending")).toBe(true);
    const kept = ShortsStore.open(database, "studio-tool-secret");
    expect(kept.listTopics()).toHaveLength(13);
    kept.close();
  });

  it("does not download or delete local files when it is not the Windows worker", async () => {
    const root = tempRoot();
    writeFileSync(join(root, "data", "oauth-backup.json"), "{\"kept\":true}");
    writeFileSync(join(root, "data", "desk.sqlite"), "sqlite");
    const before = inspectStudioTools(root, { SHORTS_PIPER: "", SHORTS_BLENDER: "" });
    const after = await ensureWindowsStudio(root);
    expect(after.piperReady).toBe(before.piperReady);
    expect(after.blender).toBe(false);
    expect(readFileSync(join(root, "data", "oauth-backup.json"), "utf8")).toBe("{\"kept\":true}");
    expect(readFileSync(join(root, "data", "desk.sqlite"), "utf8")).toBe("sqlite");
    expect(existsSync(join(root, "data", "voices"))).toBe(true);
  });
});

function tempRoot() {
  const root = mkdtempSync(join(tmpdir(), "shorts-studio-"));
  roots.push(root);
  mkdirSync(join(root, "data", "voices"), { recursive: true });
  return root;
}
