import { existsSync, readFileSync } from "fs";
import { join } from "path";
import type { KidsEpisodePlan } from "./compose";
import { saveEpisodeFiles, completedFrameCount, probeFile } from "./package";
import { startLocalKidsRender } from "./local-render";
import { diagnoseKidsHost, formatKidsDiagnosis, type KidsDiagnostic } from "./windows-diagnostic";
import { workerRevision } from "../revision";
import { sgtParts } from "../time";

export type KidsWorkerReport = {
  id: string;
  status: "rendering" | "complete" | "blocked" | "noted";
  framesDone: number;
  message: string;
  testedOnWindows: boolean;
  pictureSeconds?: number;
  audioSeconds?: number;
  workerCommit?: string;
  diagnostic: KidsDiagnostic;
  frames?: number;
  validationOk?: boolean;
  outputPath?: string;
  quality?: "final" | "draft" | "preview";
  stages?: Record<string, { status: "pending" | "running" | "done" | "failed"; detail?: string }>;
  voice?: { engine: string; license: string; commercialUse: boolean };
  checks?: Array<{ name: string; ok: boolean; detail: string }>;
};

function reportMessage(message: string) {
  return message.length > 3500 ? message.slice(0, 3500) : message;
}

export function produceKidsOnWorker(episode: KidsEpisodePlan, root = process.cwd(), options?: { startRender?: boolean }) {
  const diagnostic = diagnoseKidsHost({ root });
  const message = reportMessage(formatKidsDiagnosis(diagnostic));
  const workerCommit = workerRevision() || undefined;
  if (!diagnostic.testedOnWindows || !diagnostic.readyToRender) {
    return {
      ok: true as const,
      message,
      kidsReport: {
        id: episode.id,
        status: "blocked" as const,
        framesDone: 0,
        message,
        testedOnWindows: diagnostic.testedOnWindows,
        workerCommit,
        diagnostic,
      },
    };
  }
  const saved = saveEpisodeFiles(join(root, "data", "kids-episodes"), episode);
  if (episode.engine === "studio") return produceStudioEpisode(episode, saved.folder, diagnostic, workerCommit, options);
  const local = readLocalResult(saved.folder, episode.frames, episode.fps);
  if (local.complete) {
    return {
      ok: true as const,
      message: `${episode.title} is saved in ${saved.folder}. The picture and soundtrack both last ${episode.seconds} seconds. Nothing was uploaded.`,
      kidsReport: {
        id: episode.id,
        status: "complete" as const,
        framesDone: episode.frames,
        message: "The picture and soundtrack were checked on the Windows laptop.",
        testedOnWindows: true,
        pictureSeconds: local.pictureSeconds,
        audioSeconds: local.audioSeconds,
        workerCommit,
        diagnostic,
      },
    };
  }
  if (options?.startRender === false) {
    return {
      ok: true as const,
      message: `${episode.title}: the Windows tools passed. Blender was not started because a Shorts job is already in progress.`,
      kidsReport: {
        id: episode.id,
        status: "noted" as const,
        framesDone: local.framesDone,
        message: "The Windows tools passed. Blender was not started because a Shorts job is already in progress.",
        testedOnWindows: true,
        workerCommit,
        diagnostic,
      },
    };
  }
  const render = startLocalKidsRender(saved.folder, "win32");
  const rendering = render.spawn || render.busy || local.framesDone > 0;
  return {
    ok: rendering,
    message: `${episode.title}: ${render.message}`,
    kidsReport: {
      id: episode.id,
      status: rendering ? ("rendering" as const) : ("blocked" as const),
      framesDone: local.framesDone,
      message: render.message,
      testedOnWindows: true,
      workerCommit,
      diagnostic,
    },
  };
}

export function readLocalResult(folder: string, frames: number, fps: number) {
  const counted = completedFrameCount(join(folder, "frames"), frames);
  const video = join(folder, "episode.mp4");
  const audio = join(folder, "episode-audio.wav");
  if (!existsSync(video) || !existsSync(audio) || counted.done !== frames) {
    return { complete: false, framesDone: counted.done, pictureSeconds: undefined, audioSeconds: undefined };
  }
  try {
    const picture = Number(probeFile(video).format?.duration || 0);
    const sound = Number(probeFile(audio).format?.duration || 0);
    const target = frames / fps;
    const complete = Math.abs(picture - target) <= 0.15 && Math.abs(sound - target) <= 0.15;
    return { complete, framesDone: counted.done, pictureSeconds: picture, audioSeconds: sound };
  } catch {
    return { complete: false, framesDone: counted.done, pictureSeconds: undefined, audioSeconds: undefined };
  }
}

type StudioStatus = {
  stages?: Record<string, { status: "pending" | "running" | "done" | "failed"; detail?: string }>;
  error?: { stage: string; message: string };
  voice?: { engine: string; license: string; commercialUse: boolean };
};

type StudioValidation = {
  ok: boolean;
  output: string;
  seconds: number;
  frames: number;
  quality: "final" | "draft" | "preview";
  checks: Array<{ name: string; ok: boolean; detail: string }>;
};

function readJson<T>(file: string): T | null {
  if (!existsSync(file)) return null;
  try {
    return JSON.parse(readFileSync(file, "utf8")) as T;
  } catch {
    return null;
  }
}

/** What the studio pipeline left in the episode folder on this laptop. */
export function readStudioResult(folder: string) {
  const status = readJson<StudioStatus>(join(folder, "studio-status.json"));
  const validation = readJson<StudioValidation>(join(folder, "validation.json"));
  const timeline = readJson<{ frames: number; fps: number }>(join(folder, "timeline.json"));
  const frames = timeline?.frames;
  const framesDone = frames ? completedFrameCount(join(folder, "frames"), frames).done : 0;
  const stages = Object.fromEntries(
    Object.entries(status?.stages ?? {}).map(([key, value]) => [key, { status: value.status, detail: value.detail?.slice(0, 600) }]),
  );
  const voice = status?.voice ? { engine: status.voice.engine, license: status.voice.license, commercialUse: status.voice.commercialUse } : undefined;
  let pictureSeconds: number | undefined;
  let audioSeconds: number | undefined;
  const output = validation?.output && existsSync(validation.output) ? validation.output : undefined;
  if (output) {
    try {
      const probe = probeFile(output);
      pictureSeconds = Number(probe.format?.duration || 0);
      const audio = (probe.streams || []).find((stream) => stream.codec_type === "audio");
      audioSeconds = Number(audio?.duration || 0);
    } catch {
      pictureSeconds = undefined;
    }
  }
  const complete = Boolean(validation?.ok && validation.quality === "final" && output && frames);
  return {
    complete,
    frames,
    // Frames are removed after the MP4 passes, so a passing check counts them all.
    framesDone: complete && frames ? frames : framesDone,
    stages,
    voice,
    validation,
    output,
    pictureSeconds,
    audioSeconds,
    error: status?.error,
  };
}

function produceStudioEpisode(
  episode: KidsEpisodePlan,
  folder: string,
  diagnostic: KidsDiagnostic,
  workerCommit: string | undefined,
  options?: { startRender?: boolean },
) {
  const local = readStudioResult(folder);
  const shared = {
    id: episode.id,
    testedOnWindows: true,
    workerCommit,
    diagnostic,
    frames: local.frames,
    stages: local.stages,
    voice: local.voice,
    checks: local.validation?.checks.slice(0, 40).map((check) => ({ name: check.name.slice(0, 60), ok: check.ok, detail: check.detail.slice(0, 300) })),
    validationOk: local.validation?.ok,
    quality: local.validation?.quality,
    outputPath: local.output,
  };
  if (local.complete) {
    return {
      ok: true as const,
      message: `${episode.title} is saved at ${local.output}. Every check passed. Nothing was uploaded.`,
      kidsReport: {
        ...shared,
        status: "complete" as const,
        framesDone: local.framesDone,
        message: "The Hindi story episode passed every check on the Windows laptop.",
        pictureSeconds: local.pictureSeconds,
        audioSeconds: local.audioSeconds,
      },
    };
  }
  // A failed check or a missing Hindi voice needs a person; Blender crashes are retried.
  const needsPerson = local.validation?.ok === false || ["story", "narration"].includes(local.error?.stage ?? "");
  if (needsPerson) {
    const message = reportMessage(`${local.error?.stage ?? "validate"}: ${local.error?.message ?? "The MP4 did not pass every check."}`);
    return { ok: true as const, message, kidsReport: { ...shared, status: "blocked" as const, framesDone: local.framesDone, message } };
  }
  if (options?.startRender === false) {
    const message = "The Windows tools passed. The studio was not started because a Shorts job is already in progress.";
    return { ok: true as const, message: `${episode.title}: ${message}`, kidsReport: { ...shared, status: "noted" as const, framesDone: local.framesDone, message } };
  }
  const window = renderWindow();
  if (!window.open) {
    return { ok: true as const, message: `${episode.title}: ${window.message}`, kidsReport: { ...shared, status: "noted" as const, framesDone: local.framesDone, message: window.message } };
  }
  const render = startLocalKidsRender(folder, "win32");
  const message = local.error ? `${render.message} The last try stopped at ${local.error.stage}; it continues from the finished work.` : render.message;
  return {
    ok: render.spawn || render.busy,
    message: `${episode.title}: ${message}`,
    kidsReport: { ...shared, status: render.spawn || render.busy ? ("rendering" as const) : ("blocked" as const), framesDone: local.framesDone, message: reportMessage(message) },
  };
}

/**
 * Optional render window, for example KIDS_RENDER_WINDOW=07-10 (Malaysia time).
 * Only starting a new render waits for the window; a running render is never stopped.
 */
export function renderWindow(now = new Date(), setting = process.env.KIDS_RENDER_WINDOW) {
  const match = /^(\d{1,2})-(\d{1,2})$/.exec((setting || "").trim());
  if (!match) return { open: true, message: "" };
  const start = Number(match[1]);
  const end = Number(match[2]);
  const hour = sgtParts(now).hour;
  const open = start <= end ? hour >= start && hour < end : hour >= start || hour < end;
  return {
    open,
    message: open ? "" : `New kids renders start between ${start}:00 and ${end}:00 Malaysia time. The episode stays queued.`,
  };
}
