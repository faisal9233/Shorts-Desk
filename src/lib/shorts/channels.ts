import { MAX_CHANNELS, MAX_DAILY_TARGET, PILOT_DAILY_TARGET, type Channel } from "./types";

const KEPT_STATUSES = new Set(["script_ready", "production", "rendering", "quality_check", "approved", "publishing", "published"]);

export function planChannel(
  existing: Channel[],
  input: { name: string; niche: string; dailyTarget?: number },
  nowIso: string,
  id: string,
) {
  const name = input.name.replace(/\s+/g, " ").trim();
  const niche = input.niche.replace(/\s+/g, " ").trim();
  if (name.length < 2 || name.length > 80) return { ok: false as const, reason: "Channel name must be 2 to 80 characters." };
  if (niche.length < 2 || niche.length > 80) return { ok: false as const, reason: "Niche must be 2 to 80 characters." };
  if (existing.length >= MAX_CHANNELS) return { ok: false as const, reason: "The desk stops at 10 channels." };
  if (existing.some((channel) => channel.name.toLowerCase() === name.toLowerCase())) {
    return { ok: false as const, reason: "A channel with that name already exists." };
  }
  const dailyTarget = clampDailyTarget(input.dailyTarget);
  const hasPilot = existing.some((channel) => channel.activation === "pilot");
  const channel: Channel = {
    id,
    name,
    youtubeChannelId: null,
    niche,
    connectionStatus: "not_connected",
    dailyTarget,
    activation: hasPilot ? "standby" : "pilot",
    agentStatus: "idle",
    subscriberCount: null,
    totalViews: null,
    viewsSource: "none",
    revenueMicros: null,
    revenueSource: "none",
    createdAt: nowIso,
  };
  return { ok: true as const, channel };
}

export function planActivation(existing: Channel[], channelId: string, replacePilot: boolean) {
  const target = existing.find((channel) => channel.id === channelId);
  if (!target) return { ok: false as const, reason: "Channel not found." };
  if (target.activation === "disabled") return { ok: false as const, reason: "This channel is disabled." };
  const otherPilot = existing.find((channel) => channel.activation === "pilot" && channel.id !== channelId);
  if (otherPilot && !replacePilot) {
    return {
      ok: false as const,
      reason: `Pilot mode keeps ${otherPilot.name} as the only active channel. Confirm a replacement to switch pilots. A second channel is not activated alongside it.`,
    };
  }
  return { ok: true as const, demoteIds: otherPilot ? [otherPilot.id] : [] };
}

export function slotsUsed(
  videos: Array<{ channelId: string; status: string; createdAt: string }>,
  channelId: string,
  dayStartMs: number,
) {
  return videos.filter((video) => {
    if (video.channelId !== channelId) return false;
    if (!KEPT_STATUSES.has(video.status)) return false;
    return new Date(video.createdAt).getTime() >= dayStartMs;
  }).length;
}

export function clampDailyTarget(value?: number) {
  if (value == null || !Number.isFinite(value)) return PILOT_DAILY_TARGET;
  return Math.min(MAX_DAILY_TARGET, Math.max(1, Math.round(value)));
}

export function dailyLimitMessage(input: { name: string; kept: number; published: number; target: number }) {
  const waiting = Math.max(0, input.kept - input.published);
  return `${input.name} has reached today's target of ${input.target} Shorts for this Singapore day. ${input.published} published and ${waiting} waiting for review. Failed videos and uploads that did not succeed are not counted. The count resets at midnight Singapore time.`;
}
