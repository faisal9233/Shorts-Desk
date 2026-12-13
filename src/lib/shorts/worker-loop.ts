import { pollDesk, type PollResult } from "./desk-poll";
import type { KidsEpisodePlan } from "./kids/compose";
import { redactSecret } from "./worker-setup";
import type { TopicJob } from "./types";

const FIRST_WAIT_MS = 20_000;
const MAX_WAIT_MS = 120_000;

export async function runDeskLoop(input: {
  deskUrl: string;
  token: string;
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
  poll?: typeof pollDesk;
  sleep?: (ms: number) => Promise<void>;
  continueLoop?: () => boolean;
  onMessage?: (message: string) => void;
  onActivity?: (state: "idle" | "busy") => void;
  maxCycles?: number;
}) {
  const poll = input.poll || pollDesk;
  const sleep = input.sleep || ((ms: number) => new Promise((resolve) => setTimeout(resolve, ms)));
  const say = input.onMessage || ((message: string) => console.log(message));
  const again = input.continueLoop || (() => process.env.WORKER_LOOP === "1");
  let wait = FIRST_WAIT_MS;
  let cycles = 0;
  do {
    input.onActivity?.("busy");
    try {
      const result = await poll({
        deskUrl: input.deskUrl,
        token: input.token,
        renderJob: input.renderJob,
        prepareKids: input.prepareKids,
        reportHost: input.reportHost,
        uploadLocal: input.uploadLocal,
        label: input.label,
        onHeartbeat: input.onHeartbeat,
        resetAck: input.resetAck,
        readMirror: input.readMirror,
        writeMirror: input.writeMirror,
        studioTick: input.studioTick,
      });
      wait = FIRST_WAIT_MS;
      input.onActivity?.("idle");
      say(redactSecret(result.message, input.token));
    } catch (error) {
      const reason = error instanceof Error ? error.message : "network error";
      input.onActivity?.("idle");
      say(redactSecret(`The hosted desk could not be reached. The worker will try again. ${reason}`, input.token));
      wait = Math.min(wait * 2, MAX_WAIT_MS);
    }
    cycles += 1;
    if (input.maxCycles && cycles >= input.maxCycles) return;
    if (!again()) return;
    await sleep(wait);
  } while (again());
}
