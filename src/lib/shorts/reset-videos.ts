import { existsSync, readdirSync, rmSync, statSync } from "fs";
import { dirname, resolve, sep } from "path";
import type { ShortsStore } from "./db";

export const RESET_CONFIRMATION = "RESET VIDEOS";

const PROTECTED = new Set(["oauth-backup.json", ".env", ".token-secret", "shorts.sqlite", "shorts.sqlite-wal", "shorts.sqlite-shm", "worker.lock", "worker.log"]);

export type ResetPreview = {
  videos: number;
  jobs: number;
  queued: number;
  failed: number;
  files: number;
  youtubeRecords: number;
};

export type ResetReport = {
  videos: number;
  jobs: number;
  filesDeleted: number;
  filesFailed: string[];
  filesLeftOnAnotherComputer: number;
  youtubeRecordsCleared: number;
  complete: boolean;
};

export function previewGeneratedWork(store: ShortsStore): ResetPreview {
  const videos = store.listVideos();
  const jobs = store.listTopics();
  const failedVideos = videos.filter((video) => video.status === "failed");
  return {
    videos: videos.length,
    jobs: jobs.length,
    queued: jobs.filter((job) => job.status === "pending" || job.status === "claimed").length,
    failed: failedVideos.length + jobs.filter((job) => job.status === "failed" && !failedVideos.some((video) => video.id === job.resultVideoId)).length,
    files: videos.filter((video) => video.filePath || video.thumbnailPath || video.captionsPath).length,
    youtubeRecords: videos.filter((video) => video.youtubeVideoId || video.status === "published").length,
  };
}

export function resetGeneratedWork(store: ShortsStore, mediaRoot: string): ResetReport {
  const videos = store.listVideos();
  const youtubeRecordsCleared = videos.filter((video) => video.youtubeVideoId || video.status === "published").length;
  const filesFailed: string[] = [];
  const removed = new Set<string>();
  let filesDeleted = 0;
  let filesLeftOnAnotherComputer = 0;
  const root = resolve(mediaRoot);
  for (const video of videos) {
    for (const path of [video.filePath, video.thumbnailPath, video.captionsPath]) {
      if (!path) continue;
      const full = resolve(path);
      if (!inside(root, full)) {
        filesLeftOnAnotherComputer += 1;
        continue;
      }
      const folder = parentInside(root, full);
      const target = folder || full;
      if (removed.has(target)) continue;
      removed.add(target);
      if (deletePath(target, filesFailed)) filesDeleted += 1;
    }
  }
  if (existsSync(root)) {
    for (const name of readdirSync(root)) {
      if (PROTECTED.has(name)) continue;
      const target = resolve(root, name);
      if (!inside(root, target) || removed.has(target)) continue;
      removed.add(target);
      if (deletePath(target, filesFailed)) filesDeleted += 1;
    }
  }
  const cleared = store.clearGeneratedRecords();
  const complete = filesFailed.length === 0 && filesLeftOnAnotherComputer === 0;
  return {
    videos: cleared.videos,
    jobs: cleared.jobs,
    filesDeleted,
    filesFailed,
    filesLeftOnAnotherComputer,
    youtubeRecordsCleared,
    complete,
  };
}

function parentInside(root: string, file: string) {
  const folder = dirname(file);
  if (!inside(root, folder)) return null;
  const parent = dirname(folder);
  return parent === root ? folder : null;
}

function inside(root: string, target: string) {
  const prefix = root.endsWith(sep) ? root : root + sep;
  return target.startsWith(prefix);
}

function deletePath(target: string, failed: string[]) {
  try {
    if (!existsSync(target)) return false;
    const info = statSync(target);
    rmSync(target, { recursive: info.isDirectory(), force: true });
    return true;
  } catch (error) {
    failed.push(`${target}: ${error instanceof Error ? error.message : "could not delete"}`);
    return false;
  }
}
