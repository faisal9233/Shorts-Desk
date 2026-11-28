import { join } from "path";
import { ShortsStore } from "./db";

const globalStore = globalThis as unknown as { __shortsStore?: ShortsStore };

export function getStore() {
  if (!globalStore.__shortsStore) {
    const path = process.env.SHORTS_DB_PATH || join(process.cwd(), "data", "shorts.sqlite");
    const secret = process.env.TOKEN_SECRET || "local-dev-token-secret-change-me";
    const store = ShortsStore.open(path, secret);
    if (store.listChannels().length === 0) {
      store.createChannel({ name: "Pilot explainers", niche: "careful explanations", dailyTarget: 3 });
    }
    globalStore.__shortsStore = store;
  }
  return globalStore.__shortsStore;
}

export function mediaDir() {
  return process.env.SHORTS_MEDIA_DIR || join(process.cwd(), "data", "media");
}

export function resetStoreForTests() {
  globalStore.__shortsStore?.close();
  globalStore.__shortsStore = undefined;
}
