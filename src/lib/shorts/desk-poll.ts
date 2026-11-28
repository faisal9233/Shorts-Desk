import { spawnSync } from "child_process";
import { normalizeWorkerToken } from "./env-file";
import type { TopicJob } from "./types";

export type PollResult = {
  ok: boolean;
  message: string;
  videoId?: string;
  report?: Record<string, unknown>;
};

export async function pollDesk(input: {
  deskUrl: string;
  token: string;
  fetchImpl?: typeof fetch;
  renderJob: (job: TopicJob) => Promise<PollResult>;
  label?: string;
}) {
  const fetchImpl = input.fetchImpl || fetch;
  const token = normalizeWorkerToken(input.token, { allowAssignment: true });
  if (token.length < 16) return { ok: false as const, message: "WORKER_TOKEN is missing or shorter than 16 characters." };
  const root = input.deskUrl.replace(/\/$/, "");
  const headers = { authorization: `Bearer ${token}`, "content-type": "application/json" };
  const heartbeat = await fetchImpl(`${root}/api/worker/heartbeat`, {
    method: "POST",
    headers,
    body: JSON.stringify({
      label: input.label || "laptop",
      ffmpeg: commandOk("ffmpeg", ["-version"]),
      espeak: commandOk("espeak-ng", ["--version"]),
    }),
  });
  if (!heartbeat.ok) return { ok: false as const, message: "The desk refused the worker heartbeat." };
  const jobsResponse = await fetchImpl(`${root}/api/worker/jobs`, { headers });
  if (!jobsResponse.ok) return { ok: false as const, message: "The desk did not hand over a job." };
  const body = (await jobsResponse.json()) as { jobs?: TopicJob[] };
  const job = body.jobs?.[0];
  if (!job) return { ok: true as const, message: "No job is waiting. The worker stayed idle." };
  const rendered = await input.renderJob(job);
  const reported = await fetchImpl(`${root}/api/worker/result`, {
    method: "POST",
    headers,
    body: JSON.stringify({ jobId: job.id, ok: rendered.ok, message: rendered.message, videoId: rendered.videoId, ...(rendered.report || {}) }),
  });
  if (!reported.ok) return { ok: false as const, message: "The render finished locally, but the desk did not accept the report." };
  return { ok: rendered.ok, message: rendered.message, videoId: rendered.videoId };
}

function commandOk(bin: string, args: string[]) {
  const result = spawnSync(bin, args, { encoding: "utf8" });
  return !result.error && result.status === 0;
}
