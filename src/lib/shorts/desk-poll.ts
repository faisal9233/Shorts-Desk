import { inspectEspeak } from "./espeak";
import { inspectStudioTools } from "./studio-tools";
import { diskUsage } from "./system";
import { normalizeWorkerToken } from "./env-file";
import { mergeOauthBackup, parseOauthBackup, readOauthBackup, writeOauthBackup } from "./oauth-backup";
import type { KidsEpisodePlan } from "./kids/compose";
import type { TopicJob } from "./types";

import type { KidsWorkerReport } from "./kids/produce";
import { workerRevision } from "./revision";
import { readFacebookBackup, writeFacebookBackup } from "../studio/facebook-backup";
import { readArmBackup, writeArmBackup } from "../studio/arm-backup";

export type PollResult = {
  ok: boolean;
  message: string;
  videoId?: string;
  report?: Record<string, unknown>;
  kidsReport?: KidsWorkerReport | null;
};

export async function pollDesk(input: {
  deskUrl: string;
  token: string;
  fetchImpl?: typeof fetch;
  renderJob: (job: TopicJob) => Promise<PollResult>;
  prepareKids?: (episode: KidsEpisodePlan, options?: { startRender?: boolean }) => Promise<PollResult>;
  reportHost?: () => { testedOnWindows: boolean; readyToRender: boolean; checks: Array<{ name: string; status: "pass" | "fail" | "not_tested"; detail: string }>; workerCommit?: string; updateMessage?: string };
  uploadLocal?: (upload: { videoId: string; accessToken: string }) => Promise<{ ok: boolean; youtubeVideoId?: string; url?: string; error?: string; quota?: boolean }>;
  label?: string;
  onHeartbeat?: (body: { dailyTarget?: number; resetGeneration?: string | null }) => void;
  resetAck?: () => { id: string; failures: string[] } | null;
  readMirror?: () => unknown;
  writeMirror?: (payload: string) => void;
  studioTick?: () => Promise<string>;
}) {
  const fetchImpl = input.fetchImpl || fetch;
  const token = normalizeWorkerToken(input.token, { allowAssignment: true });
  if (token.length < 16) return { ok: false as const, message: "WORKER_TOKEN is missing or shorter than 16 characters." };
  const root = input.deskUrl.replace(/\/$/, "");
  const headers = { authorization: `Bearer ${token}`, "content-type": "application/json" };
  const speech = inspectEspeak();
  const deskRoot = process.env.SHORTS_DESK_ROOT || process.cwd();
  const studio = inspectStudioTools(deskRoot);
  const facebookBackup = readFacebookBackup(deskRoot);
  const armBackup = readArmBackup(deskRoot);
  const savedBackup = mergeOauthBackup(readOauthBackup(deskRoot), parseOauthBackup(input.readMirror?.()));
  const disk = diskUsage(deskRoot);
  const ack = input.resetAck?.() || null;
  const heartbeat = await fetchImpl(`${root}/api/worker/heartbeat`, {
    method: "POST",
    headers,
    body: JSON.stringify({
      label: input.label || "laptop",
      ffmpeg: studio.ffmpeg,
      ffprobe: studio.ffprobe,
      piper: studio.piperReady,
      piperVoice: studio.voiceId || undefined,
      piperDetail: studio.piperDetail,
      blender: studio.blender,
      blenderPath: studio.blenderPath || undefined,
      espeak: speech.ok,
      espeakPath: speech.binary || undefined,
      espeakVoice: speech.voice || undefined,
      espeakGender: speech.gender || undefined,
      espeakDetail: speech.detail,
      oauthBackup: savedBackup.length ? savedBackup : undefined,
      facebookBackup: facebookBackup || undefined,
      armBackup: armBackup || undefined,
      ...(ack ? { resetAck: ack.id, resetFailures: ack.failures } : {}),
      diskFreeBytes: Math.max(0, Math.floor(disk.freeBytes)),
      diskTotalBytes: Math.max(0, Math.floor(disk.totalBytes)),
      ...(workerRevision() ? { revision: workerRevision() } : {}),
    }),
  });
  if (!heartbeat.ok) return { ok: false as const, message: "The desk refused the worker heartbeat." };
  const heartbeatBody = (await heartbeat.json().catch(() => null)) as { oauthMirror?: unknown; facebookMirror?: unknown; armMirror?: unknown; dailyTarget?: number; resetGeneration?: string | null } | null;
  const mirror = parseOauthBackup(heartbeatBody?.oauthMirror);
  if (mirror.length) {
    const merged = mergeOauthBackup(savedBackup, mirror);
    writeOauthBackup(deskRoot, merged);
    input.writeMirror?.(JSON.stringify(merged));
  } else if (savedBackup.length) {
    writeOauthBackup(deskRoot, savedBackup);
    input.writeMirror?.(JSON.stringify(savedBackup));
  }
  writeFacebookBackup(deskRoot, facebookBackup, heartbeatBody?.facebookMirror);
  writeArmBackup(deskRoot, armBackup, heartbeatBody?.armMirror);
  if (typeof heartbeatBody?.dailyTarget === "number") input.onHeartbeat?.({ dailyTarget: heartbeatBody.dailyTarget });
  let studioMessage = "";
  if (input.studioTick) {
    try {
      studioMessage = await input.studioTick();
    } catch (error) {
      // The kids studio must never stop the heartbeat or the Shorts queue.
      studioMessage = `The studio step stopped: ${error instanceof Error ? error.message : "unknown error"}`;
    }
  }
  if (input.reportHost) {
    try {
      await fetchImpl(`${root}/api/kids/diagnostic`, {
        method: "POST",
        headers,
        body: JSON.stringify(input.reportHost()),
      });
    } catch {
      // A tool report must not stop the Shorts queue or start a second render.
    }
  }
  const jobsResponse = await fetchImpl(`${root}/api/worker/jobs`, { headers });
  if (!jobsResponse.ok) return { ok: false as const, message: "The desk did not hand over a job." };
  const body = (await jobsResponse.json()) as { jobs?: TopicJob[] };
  const job = body.jobs?.[0];
  if (input.prepareKids) {
    const kidsResponse = await fetchImpl(`${root}/api/kids/job`, { headers });
    if (kidsResponse.ok) {
      const kids = (await kidsResponse.json().catch(() => null)) as { episode?: KidsEpisodePlan | null } | null;
      if (kids?.episode?.upload === false) {
        const prepared = await input.prepareKids(kids.episode, { startRender: !job });
        if (prepared.kidsReport) {
          await fetchImpl(`${root}/api/kids/job`, {
            method: "POST",
            headers,
            body: JSON.stringify(prepared.kidsReport),
          });
        }
        if (!job) return { ok: prepared.ok, message: prepared.message, videoId: prepared.videoId };
      }
    }
  }
  if (!job) return { ok: true as const, message: studioMessage || "No job is waiting. The worker stayed idle." };
  const rendered = await input.renderJob(job);
  const reported = await fetchImpl(`${root}/api/worker/result`, {
    method: "POST",
    headers,
    body: JSON.stringify({ jobId: job.id, ok: rendered.ok, message: rendered.message, videoId: rendered.videoId, ...(rendered.report || {}) }),
  });
  if (!reported.ok) return { ok: false as const, message: "The render finished locally, but the desk did not accept the report." };
  if (!rendered.ok || !rendered.videoId || !input.uploadLocal) return { ok: rendered.ok, message: rendered.message, videoId: rendered.videoId };
  const decisionResponse = await fetchImpl(`${root}/api/worker/publish`, {
    method: "POST",
    headers,
    body: JSON.stringify({ videoId: rendered.videoId }),
  });
  const decision = (await decisionResponse.json().catch(() => null)) as { upload?: boolean; accessToken?: string; message?: string } | null;
  if (!decision?.upload || !decision.accessToken) {
    return { ok: rendered.ok, message: [rendered.message, decision?.message].filter(Boolean).join(" "), videoId: rendered.videoId };
  }
  let uploaded: { ok: boolean; youtubeVideoId?: string; url?: string; error?: string; quota?: boolean };
  try {
    uploaded = await input.uploadLocal({ videoId: rendered.videoId, accessToken: decision.accessToken });
  } catch (error) {
    const reason = error instanceof Error ? error.message : "The upload stopped.";
    uploaded = { ok: false, error: reason.split(decision.accessToken).join("[redacted]") };
  }
  await fetchImpl(`${root}/api/worker/published`, {
    method: "POST",
    headers,
    body: JSON.stringify({
      videoId: rendered.videoId,
      ok: uploaded.ok,
      youtubeVideoId: uploaded.youtubeVideoId,
      url: uploaded.url,
      error: uploaded.error,
      quota: uploaded.quota,
    }),
  });
  const uploadMessage = uploaded.ok ? "Uploaded." : uploaded.error || "The Short was not uploaded.";
  return { ok: uploaded.ok, message: `${rendered.message} ${uploadMessage}`.split(decision.accessToken).join("[redacted]"), videoId: rendered.videoId };
}
