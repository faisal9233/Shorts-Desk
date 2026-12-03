import type { ShortsStore } from "./db";

const CAP = /already used\s+\d+\s+of\s+\d+\s+shorts|reached today's target of\s+\d+|today's target of\s+\d+\s+shorts/i;

export function isGenerationCapMessage(message: string) {
  return CAP.test(message);
}

export function reopenGenerationCaps(store: ShortsStore) {
  const capped = store.listVideos().filter((video) => video.error && isGenerationCapMessage(video.error));
  const cappedIds = new Set(capped.map((video) => video.id));
  for (const video of capped) {
    if (video.status === "failed") store.transition(video.id, "draft", { error: null });
    else store.saveFields(video.id, { error: null });
    const queued = store.queueFor(video.id);
    if (queued && isGenerationCapMessage(queued.reason)) {
      store.enqueue(video.id, "waiting_quality", "Queued again. Nothing was uploaded.");
    }
  }
  let jobs = 0;
  for (const job of store.listTopics()) {
    if (!job.resultVideoId || !cappedIds.has(job.resultVideoId)) continue;
    if (job.status === "pending") continue;
    store.reopenTopic(job.id);
    jobs += 1;
  }
  return { videos: capped.length, jobs };
}
