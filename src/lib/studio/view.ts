import { counts, todaySnapshot } from "./engine";
import type { StudioDb } from "./db";

/** The small, client-safe shape of today's work (no script or thumbnail payloads). */
export function todayView(db: StudioDb, now = new Date()) {
  const snap = todaySnapshot(db, now);
  return {
    dayKey: snap.dayKey,
    run: snap.run ? { id: snap.run.id, status: snap.run.status, report: snap.run.report, topicNo: snap.run.topicNo } : null,
    topic: snap.topic ? { no: snap.topic.no, title: snap.topic.title, category: snap.topic.category, learn: snap.topic.learn, friend: snap.topic.friend } : null,
    steps: snap.steps ? snap.steps.map((step) => ({ agent: step.agent, status: step.status, message: step.message })) : null,
    progress: snap.progress,
  };
}

export function studioOverview(db: StudioDb, now = new Date()) {
  return { today: todayView(db, now), counts: counts(db) };
}
