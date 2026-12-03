import { instructionLeak } from "./lessons";
import { AI_DISCLOSURE, type MediaProbe, type QualityReport, type Scene, type VisualAsset } from "./types";

export type NarrationVoice = {
  id: string;
  name: string;
  gender: string;
  language: string;
};

export type QualityInput = {
  probe: MediaProbe | null;
  narration: string;
  title: string;
  description: string;
  disclosure: string;
  assets: VisualAsset[];
  duplicate: boolean;
  repetitive: boolean;
  scriptAccepted: boolean;
  scriptReason?: string;
  hasMusic: boolean;
  voice?: NarrationVoice | null;
  scenes?: Scene[];
};

const ALLOWED_LICENSES = new Set(["original-generated", "cc0", "public-domain"]);

export function runQualityChecks(input: QualityInput): QualityReport {
  const probe = input.probe;
  const ratio = probe && probe.width > 0 ? probe.height / probe.width : 0;
  const checks = [
    check("file_exists", "Video file exists", Boolean(probe?.exists), probe?.exists ? "The file is on disk." : "No video file was found."),
    check("playable", "File is playable", Boolean(probe?.playable), probe?.playable ? "ffprobe read a video stream." : "ffprobe could not read a playable video stream."),
    check(
      "aspect_ratio",
      "Vertical 9:16 aspect ratio",
      ratio > 1.7 && ratio < 1.85,
      ratio ? `Height ÷ width is ${ratio.toFixed(3)}.` : "Aspect ratio is unknown.",
    ),
    check(
      "resolution",
      "1080×1920 resolution",
      probe?.width === 1080 && probe?.height === 1920,
      probe ? `${probe.width}×${probe.height}.` : "Resolution is unknown.",
    ),
    check(
      "duration",
      "Duration inside the Shorts target",
      Boolean(probe && probe.durationSec >= 15 && probe.durationSec <= 60),
      probe ? `${probe.durationSec.toFixed(1)} seconds. Target is 15 to 60.` : "Duration is unknown.",
    ),
    check("audio_present", "Narration audio is present", Boolean(probe?.hasAudio && (probe.meanVolumeDb ?? -99) > -40), probe?.hasAudio ? "An audio stream is present." : "No audio stream."),
    check(
      "female_voice",
      "Narration voice is female English",
      femaleVoice(input.voice),
      femaleVoice(input.voice) ? `Voice ${input.voice?.name} (${input.voice?.id}).` : "A female English voice was not confirmed. The video is not ready.",
    ),
    check(
      "loudness",
      "Audio is not excessively loud",
      probe?.maxVolumeDb != null && probe.maxVolumeDb <= -1 && (probe.meanVolumeDb ?? -99) <= -8,
      probe?.maxVolumeDb == null ? "Loudness was not measured." : `Peak ${probe.maxVolumeDb.toFixed(1)} dB, mean ${probe.meanVolumeDb?.toFixed(1) ?? "unknown"} dB.`,
    ),
    check(
      "captions_sync",
      "Captions cover the narration",
      Boolean(probe && probe.captionCueCount >= 4 && Math.abs(probe.captionEndSec - probe.durationSec) <= 0.45),
      probe ? `${probe.captionCueCount} cues, ending at ${probe.captionEndSec.toFixed(2)}s.` : "No caption timing.",
    ),
    check("script_original", "Script is specific to the supplied note", input.scriptAccepted, input.scriptReason || "The script was built from the owner note and adds no statistics."),
    check(
      "visual_rights",
      "Visuals have an acceptable license",
      input.assets.length > 0 && input.assets.every((asset) => asset.commercialUse && ALLOWED_LICENSES.has(asset.license)),
      input.assets.length ? input.assets.map((asset) => asset.license).join(", ") : "No visual asset record.",
    ),
    check("no_music", "No copyrighted music or third-party clips", !input.hasMusic, input.hasMusic ? "A copyrighted music bed was declared." : "Any music or effects in the timeline were generated on this computer."),
    check("not_duplicate", "Not a duplicate or near-duplicate", !input.duplicate && !input.repetitive, input.duplicate ? "This script identity already exists." : input.repetitive ? "The wording is too close to an existing Short." : "No close match in the library."),
    check("title", "Title is plain and on-topic", titleIsHonest(input.title, input.narration), `Title: ${input.title}`),
    check("safety", "No prohibited claim in the package", input.scriptAccepted && !/miracle cure|guaranteed income/i.test(input.description), "Policy screen ran on the topic, note, and description."),
    check(
      "audience_script",
      "Narration is for the audience",
      audienceNarration(shownText(input)),
      audienceNarration(shownText(input)) ? "The spoken script and captions do not read production instructions." : "The narration or captions include an internal instruction.",
    ),
    check(
      "topic_visuals",
      "Scenes are illustrated and distinct",
      illustrated(input.scenes),
      illustrated(input.scenes)
        ? "Each scene has its own illustrated stage."
        : "The video is missing topic-specific pictures, or the scenes repeat one card.",
    ),
    check(
      "disclosure",
      "AI disclosure is in the upload package",
      input.description.includes(AI_DISCLOSURE) && input.disclosure === AI_DISCLOSURE && !/ai-assisted|synthetic voice/i.test(input.narration),
      "Disclosure stays in the description and upload metadata. It is not spoken over the hook.",
    ),
  ];
  const passed = checks.every((item) => item.passed);
  return {
    passed,
    checks,
    blockedPublish: !passed,
    summary: passed
      ? "All local checks passed. This does not guarantee YouTube approval or monetization."
      : `Blocked: ${checks.filter((item) => !item.passed).map((item) => item.label).join(", ")}.`,
  };
}

function check(id: string, label: string, passed: boolean, detail: string) {
  return { id, label, passed, detail };
}

function femaleVoice(voice: NarrationVoice | null | undefined) {
  if (!voice) return false;
  const name = voice.name.toLowerCase();
  if (name.startsWith("male")) return false;
  return voice.gender === "F" && voice.language.startsWith("en") && voice.id.length > 0;
}

function shownText(input: QualityInput) {
  const scenes = input.scenes || [];
  return [input.narration, ...scenes.map((scene) => `${scene.heading} ${scene.body} ${scene.narration}`)].join(" ");
}

function audienceNarration(narration: string) {
  return !instructionLeak(narration) && !/ai-assisted|synthetic voice|this short uses/i.test(narration);
}

function illustrated(scenes: Scene[] | undefined) {
  if (!scenes || scenes.length < 4) return false;
  const keys = scenes.map((scene) => `${scene.visual || ""}:${scene.stage ?? ""}`);
  if (scenes.some((scene) => !scene.visual || /card|generic|text|instruction/i.test(scene.visual))) return false;
  return new Set(keys).size >= 4;
}

function titleIsHonest(title: string, narration: string) {
  if (/you won'?t believe|shocking|guaranteed|100%/i.test(title)) return false;
  const words = title
    .toLowerCase()
    .replace(/[^a-z0-9\s]/g, " ")
    .split(/\s+/)
    .filter((word) => word.length > 4);
  if (words.length === 0) return false;
  const haystack = narration.toLowerCase();
  return words.some((word) => haystack.includes(word));
}

export function parseSrtEnd(srt: string) {
  const matches = [...srt.matchAll(/(\d{2}):(\d{2}):(\d{2}),(\d{3})/g)];
  if (matches.length < 2) return { cues: 0, endSec: 0 };
  const last = matches[matches.length - 1];
  if (!last) return { cues: 0, endSec: 0 };
  const endSec = Number(last[1]) * 3600 + Number(last[2]) * 60 + Number(last[3]) + Number(last[4]) / 1000;
  return { cues: Math.floor(matches.length / 2), endSec };
}
