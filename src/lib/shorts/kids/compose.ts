import { CHARACTERS, GARDEN, KIDS_FPS, KIDS_HEIGHT, KIDS_WIDTH, STAGE_SPEC, type KidsStage } from "./library";
import { sgtParts } from "../time";

export type ScenePlan = {
  action: "idle" | "walk" | "wave" | "look" | "sit";
  narration: string;
  seconds: number;
  camera: string;
};

export type KidsEpisodePlan = {
  id: string;
  dayKey: string;
  title: string;
  summary: string;
  description: string;
  tags: string[];
  stage: KidsStage;
  width: number;
  height: number;
  fps: number;
  frames: number;
  seconds: number;
  upload: false;
  characters: Array<(typeof CHARACTERS)[keyof typeof CHARACTERS]>;
  environment: typeof GARDEN;
  scenes: ScenePlan[];
  narration: string;
  validatedStages: KidsStage[];
};

const STORIES: Array<{ title: string; summary: string; lines: [string, string, string, string, string] }> = [
  {
    title: "Benny and the Yellow Feather",
    summary: "Benny finds a yellow feather on the garden path. Pip is missing one, so Benny carries it back and the two friends sit together.",
    lines: [
      "Benny wakes up in the garden and sees a yellow feather.",
      "He walks along the path with the feather held in his trunk.",
      "Pip flies down, and Benny waves the feather hello.",
      "Benny looks closely and sees it matches Pip's wing.",
      "Benny gives it back, and the friends sit in the warm grass.",
    ],
  },
  {
    title: "Momo's Quiet Picnic",
    summary: "Momo sets a picnic under the trees. The cloth slips away, and Lulu hops it back before everyone shares a pear.",
    lines: [
      "Momo sits still and smooths a picnic cloth.",
      "A breeze walks the cloth down the garden path.",
      "Lulu waves both ears and hops after it.",
      "Benny looks under a bush and finds the last corner.",
      "The friends sit down and share one sweet pear.",
    ],
  },
  {
    title: "Lulu's Lost Ribbon",
    summary: "Lulu's ribbon catches on a flower. Benny lifts it free with his trunk, and Pip sings while they rest.",
    lines: [
      "Lulu notices her ribbon is gone.",
      "She hops beside Benny as they search the path.",
      "Pip waves a wing toward the yellow flower.",
      "Benny looks at the ribbon and lifts it gently.",
      "Lulu ties it again, and everyone sits to listen to Pip.",
    ],
  },
  {
    title: "Pip's Garden Song",
    summary: "Pip wants to sing for the garden. The friends each find a quiet spot, and the song ends with a shared smile.",
    lines: [
      "Pip practices a tiny song on a low branch.",
      "Benny walks closer so he can hear every note.",
      "Momo waves a paw to the beat.",
      "Lulu looks up and keeps very still.",
      "The song ends, and the four friends sit in the sunshine.",
    ],
  },
];

const ACTIONS: ScenePlan["action"][] = ["idle", "walk", "wave", "look", "sit"];
const CAMERAS = ["wide", "follow", "close", "close", "wide"];

export function dayKeyFrom(now: Date) {
  const parts = sgtParts(now);
  return `${parts.year}-${String(parts.month).padStart(2, "0")}-${String(parts.day).padStart(2, "0")}`;
}

export function composeEpisode(dayKey: string, stage: KidsStage = "preview"): KidsEpisodePlan {
  const story = STORIES[Math.abs(hashDay(dayKey)) % STORIES.length];
  const spec = STAGE_SPEC[stage];
  const scenes = scenesFor(story.lines, spec.seconds);
  const narration = scenes.map((scene) => scene.narration).join(" ");
  return {
    id: `benny-${dayKey}-${stage}`,
    dayKey,
    title: story.title,
    summary: story.summary,
    description: `${story.summary}\n\nA landscape kids episode made on this desk. Nothing is uploaded.`,
    tags: ["kids animation", "Benny", "garden", story.title],
    stage,
    width: KIDS_WIDTH,
    height: KIDS_HEIGHT,
    fps: KIDS_FPS,
    frames: spec.frames,
    seconds: spec.seconds,
    upload: false,
    characters: [CHARACTERS.benny, CHARACTERS.pip, CHARACTERS.momo, CHARACTERS.lulu],
    environment: GARDEN,
    scenes,
    narration,
    validatedStages: [],
  };
}

function scenesFor(lines: [string, string, string, string, string], seconds: number): ScenePlan[] {
  if (seconds <= 2) {
    return [{ action: "idle", narration: lines[0], seconds, camera: "wide" }];
  }
  const weights = [5, 10, 5, 5, 5];
  const scale = seconds / weights.reduce((sum, weight) => sum + weight, 0);
  return lines.map((narration, index) => ({
    action: ACTIONS[index],
    narration,
    seconds: Math.round(weights[index] * scale * 1000) / 1000,
    camera: CAMERAS[index],
  }));
}

function hashDay(dayKey: string) {
  let value = 0;
  for (const char of dayKey) value = (value * 33 + char.charCodeAt(0)) % 100000;
  return value;
}
