export const KIDS_DB_NAME = "kids-animation.sqlite";

export const PROTECTED_DATABASES = ["shorts.sqlite", "shorts.sqlite-wal", "shorts.sqlite-shm"] as const;

export const BUNNY_GARDEN_TEST = {
  id: "bunny-garden-30",
  width: 1920,
  height: 1080,
  fps: 24,
  seconds: 30,
  frames: 720,
  outputName: "bunny-garden-test.mp4",
  upload: false,
} as const;

export function isProtectedDatabase(name: string) {
  return PROTECTED_DATABASES.some((protectedName) => protectedName === name.toLowerCase());
}
