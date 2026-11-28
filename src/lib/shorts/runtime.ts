import { randomBytes } from "crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "fs";
import { join } from "path";
import { ShortsStore } from "./db";

export type DeskStage = "production" | "preview";

const stores = new Map<string, ShortsStore>();
let renderBusy = false;

function loadTokenSecret() {
  const fromEnv = process.env.TOKEN_SECRET?.trim();
  if (fromEnv && fromEnv.length >= 16) return fromEnv;
  const dir = join(process.cwd(), "data");
  const file = join(dir, ".token-secret");
  mkdirSync(dir, { recursive: true });
  if (existsSync(file)) {
    const stored = readFileSync(file, "utf8").trim();
    if (stored.length >= 16) return stored;
  }
  const created = randomBytes(32).toString("base64url");
  writeFileSync(file, `${created}\n`, { mode: 0o600 });
  return created;
}

function openStore(stage: DeskStage) {
  const path =
    process.env.SHORTS_DB_PATH ||
    join(process.cwd(), "data", stage === "preview" ? "shorts-preview.sqlite" : "shorts.sqlite");
  const store = ShortsStore.open(path, loadTokenSecret());
  if (store.listChannels().length === 0) {
    store.createChannel({ name: "Pilot explainers", niche: "careful explanations", dailyTarget: 3 });
  }
  return store;
}

export function getStore(stage: DeskStage = "production") {
  const key = process.env.SHORTS_DB_PATH ? `path:${process.env.SHORTS_DB_PATH}` : stage;
  const existing = stores.get(key);
  if (existing) return existing;
  const store = openStore(stage);
  stores.set(key, store);
  return store;
}

export function mediaDir(stage: DeskStage = "production") {
  if (process.env.SHORTS_MEDIA_DIR) return process.env.SHORTS_MEDIA_DIR;
  return join(process.cwd(), "data", stage === "preview" ? "media-preview" : "media");
}

export function beginRender() {
  if (renderBusy) return false;
  renderBusy = true;
  return true;
}

export function finishRender() {
  renderBusy = false;
}

export function resetStoreForTests() {
  for (const store of stores.values()) store.close();
  stores.clear();
  renderBusy = false;
}
