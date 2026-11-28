import { spawn } from "child_process";
import { readFile } from "fs/promises";
import { parseSrtEnd } from "./quality";
import type { MediaProbe } from "./types";

export async function probeRendered(videoPath: string, captionsPath: string | null): Promise<MediaProbe> {
  const probed = await run("ffprobe", ["-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", videoPath]);
  let duration = 0;
  let width = 0;
  let height = 0;
  let hasAudio = false;
  let playable = false;
  try {
    const data = JSON.parse(probed.stdout) as { format?: { duration?: string }; streams?: Array<{ codec_type?: string; width?: number; height?: number }> };
    duration = Number(data.format?.duration || 0);
    const video = data.streams?.find((stream) => stream.codec_type === "video");
    width = Number(video?.width || 0);
    height = Number(video?.height || 0);
    hasAudio = Boolean(data.streams?.some((stream) => stream.codec_type === "audio"));
    playable = probed.code === 0 && duration > 0 && Boolean(video);
  } catch {
    playable = false;
  }
  const volume = await run("ffmpeg", ["-i", videoPath, "-af", "volumedetect", "-f", "null", "-"]);
  const mean = readDb(volume.stderr, "mean_volume:");
  const max = readDb(volume.stderr, "max_volume:");
  let cues = 0;
  let endSec = 0;
  if (captionsPath) {
    try {
      const timing = parseSrtEnd(await readFile(captionsPath, "utf8"));
      cues = timing.cues;
      endSec = timing.endSec;
    } catch {
      cues = 0;
    }
  }
  return {
    exists: playable || probed.code === 0,
    playable,
    width,
    height,
    durationSec: duration,
    hasAudio,
    meanVolumeDb: mean,
    maxVolumeDb: max,
    captionCueCount: cues,
    captionEndSec: endSec,
  };
}

function readDb(stderr: string, label: string) {
  const line = stderr.split("\n").find((item) => item.includes(label));
  if (!line) return null;
  const value = Number(line.split(label)[1]?.split("dB")[0]);
  return Number.isFinite(value) ? value : null;
}

function run(command: string, args: string[]) {
  return new Promise<{ code: number; stdout: string; stderr: string }>((resolve) => {
    const child = spawn(command, args);
    const out: Buffer[] = [];
    const err: Buffer[] = [];
    child.stdout.on("data", (chunk) => out.push(chunk));
    child.stderr.on("data", (chunk) => err.push(chunk));
    child.on("close", (code) => resolve({ code: code ?? 1, stdout: Buffer.concat(out).toString("utf8"), stderr: Buffer.concat(err).toString("utf8") }));
    child.on("error", (error) => resolve({ code: 1, stdout: "", stderr: error.message }));
  });
}
