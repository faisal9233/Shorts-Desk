import { existsSync } from "fs";
import { join } from "path";
import type { KidsEpisodePlan } from "./compose";
import { saveEpisodeFiles, completedFrameCount, probeFile } from "./package";
import { startLocalKidsRender } from "./local-render";
import { diagnoseKidsHost, formatKidsDiagnosis, type KidsDiagnostic } from "./windows-diagnostic";
import { workerRevision } from "../revision";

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
