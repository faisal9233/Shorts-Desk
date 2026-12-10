import { execFileSync } from "child_process";
import { existsSync, mkdirSync, statSync, writeFileSync } from "fs";
import { dirname, join } from "path";
import type { KidsEpisodePlan } from "./compose";
import { KIDS_FPS, KIDS_HEIGHT, KIDS_WIDTH } from "./library";

const MIN_FRAME_BYTES = 1024;

export function writeMusicWav(file: string, seconds: number) {
  if (existsSync(file) && statSync(file).size > 44) return file;
  const rate = 44100;
  const count = Math.max(1, Math.round(seconds * rate));
  const pcm = Buffer.alloc(count * 2);
  const melody = [262, 330, 392, 330];
  for (let index = 0; index < count; index += 1) {
    const time = index / rate;
    const freq = melody[Math.floor(time * 2) % melody.length];
    const edge = Math.min(1, time * 8, Math.max(0, seconds - time) * 8);
    const sample = Math.sin(2 * Math.PI * freq * time) * 0.18 * edge;
    pcm.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(sample * 32767))), index * 2);
  }
  const header = Buffer.alloc(44);
  header.write("RIFF", 0);
  header.writeUInt32LE(36 + pcm.length, 4);
  header.write("WAVE", 8);
  header.write("fmt ", 12);
  header.writeUInt32LE(16, 16);
  header.writeUInt16LE(1, 20);
  header.writeUInt16LE(1, 22);
  header.writeUInt32LE(rate, 24);
  header.writeUInt32LE(rate * 2, 28);
  header.writeUInt16LE(2, 32);
  header.writeUInt16LE(16, 34);
  header.write("data", 36);
  header.writeUInt32LE(pcm.length, 40);
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, Buffer.concat([header, pcm]));
  return file;
}

export function frameFile(folder: string, index: number) {
  return join(folder, `frame_${String(index).padStart(4, "0")}.png`);
}

export function completedFrameCount(folder: string, total: number) {
  const missing: number[] = [];
  for (let index = 1; index <= total; index += 1) {
    const file = frameFile(folder, index);
    if (!existsSync(file) || statSync(file).size < MIN_FRAME_BYTES) missing.push(index);
  }
  return { done: total - missing.length, total, missing };
}

export function saveEpisodeFiles(mediaRoot: string, plan: KidsEpisodePlan) {
  const folder = join(mediaRoot, plan.id);
  const frames = join(folder, "frames");
  mkdirSync(frames, { recursive: true });
  const storyPath = join(folder, "episode.json");
  const narrationPath = join(folder, "narration.txt");
  const musicPath = join(folder, "music.wav");
  if (!existsSync(storyPath)) writeFileSync(storyPath, JSON.stringify(plan, null, 2));
  if (!existsSync(narrationPath)) writeFileSync(narrationPath, plan.narration);
  const renderPath = join(folder, "render.json");
  if (plan.engine === "studio") {
    // The studio pipeline narrates, mixes, renders, and checks the episode on the laptop.
    if (!existsSync(renderPath)) {
      writeFileSync(renderPath, JSON.stringify({
        id: plan.id,
        upload: false,
        engine: "studio",
        pipeline: "shorts_worker.kids.pipeline",
        scene: "python/shorts_worker/kids/studio_scene.py",
        spec: "episode.json",
        timeline: "timeline.json",
        framesDir: "frames",
        output: "episode.mp4",
        audio: "episode-audio.wav",
        subtitles: "subtitles.srt",
        status: "studio-status.json",
        validation: "validation.json",
        progress: "progress.json",
        lock: "render.lock",
        language: "hi",
        quality: "final",
        frames: plan.frames,
        fps: plan.fps,
        width: plan.width,
        height: plan.height,
        seconds: plan.seconds,
        blender: "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe",
      }, null, 2));
    }
    return { folder, frames, storyPath, narrationPath, musicPath, renderPath };
  }
  writeMusicWav(musicPath, plan.seconds);
  if (!existsSync(renderPath)) {
    writeFileSync(renderPath, JSON.stringify({
      id: plan.id,
      upload: false,
      scene: "python/shorts_worker/kids/friends_scene.py",
      spec: "episode.json",
      framesDir: "frames",
      output: "episode.mp4",
      audio: "episode-audio.wav",
      visemes: "visemes.json",
      progress: "progress.json",
      lock: "render.lock",
      frames: plan.frames,
      fps: plan.fps,
      width: plan.width,
      height: plan.height,
      seconds: plan.seconds,
      blender: "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe",
    }, null, 2));
  }
  return { folder, frames, storyPath, narrationPath, musicPath, renderPath };
}

export function probeFile(file: string) {
  const raw = execFileSync("ffprobe", ["-v", "error", "-print_format", "json", "-show_streams", "-show_format", file], { encoding: "utf8" });
  return JSON.parse(raw) as { streams?: Array<Record<string, unknown>>; format?: { duration?: string } };
}

export function validatePicture(probe: { streams?: Array<Record<string, unknown>>; format?: { duration?: string } }, frames: number) {
  const video = (probe.streams || []).filter((stream) => stream.codec_type === "video");
  const audio = (probe.streams || []).filter((stream) => stream.codec_type === "audio");
  if (video.length !== 1) throw new Error("The episode needs one picture stream.");
  const stream = video[0];
  if (Number(stream.width) !== KIDS_WIDTH || Number(stream.height) !== KIDS_HEIGHT) {
    throw new Error(`The picture is ${stream.width}x${stream.height}.`);
  }
  const rate = String(stream.avg_frame_rate || stream.r_frame_rate || "0/1").split("/");
  const fps = Number(rate[0]) / Number(rate[1] || 1);
  if (Math.abs(fps - KIDS_FPS) > 0.01) throw new Error(`The picture is ${fps} fps.`);
  const duration = Number(probe.format?.duration || stream.duration || 0);
  const expected = frames / KIDS_FPS;
  if (Math.abs(duration - expected) > 0.08) throw new Error(`The picture is ${duration} seconds.`);
  return { width: KIDS_WIDTH, height: KIDS_HEIGHT, fps, duration, audioStreams: audio.length, frames };
}

export function assembleCheckedEpisode(input: { framesDir: string; musicPath: string; output: string; frames: number }) {
  const before = completedFrameCount(input.framesDir, input.frames);
  if (before.done !== input.frames) throw new Error("Frames are still missing. The episode file was not written.");
  const sizes = new Map<string, number>();
  for (let index = 1; index <= input.frames; index += 1) sizes.set(frameFile(input.framesDir, index), statSync(frameFile(input.framesDir, index)).size);
  execFileSync("ffmpeg", [
    "-y",
    "-framerate",
    "24",
    "-start_number",
    "1",
    "-i",
    join(input.framesDir, "frame_%04d.png"),
    "-i",
    input.musicPath,
    "-frames:v",
    String(input.frames),
    "-c:v",
    "libx264",
    "-pix_fmt",
    "yuv420p",
    "-c:a",
    "aac",
    "-shortest",
    "-r",
    "24",
    input.output,
  ], { stdio: "pipe" });
  for (const [file, size] of sizes) {
    if (statSync(file).size !== size) throw new Error("Finished frames were changed.");
  }
  const checked = validatePicture(probeFile(input.output), input.frames);
  if (checked.audioStreams < 1) throw new Error("The episode has no audio stream.");
  return checked;
}
