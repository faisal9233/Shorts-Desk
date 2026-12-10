import { CHARACTERS, GARDEN, KIDS_FPS, KIDS_HEIGHT, KIDS_WIDTH, STAGE_SPEC, type KidsStage } from "./library";
import { sgtParts } from "../time";
import { ENGLISH_NAMES } from "./stories";
import { CAST_IDS, estimateStorySeconds, type StoryPlan } from "./story-types";

export type ScenePlan = {
  action: "idle" | "walk" | "wave" | "look" | "sit" | "story";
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
  /** Story episodes only: the full Hindi script the laptop narrates and animates. */
  story?: StoryPlan;
  titleHi?: string;
  language?: "hi" | "en";
  engine?: "studio";
};

const STORIES: Array<{ title: string; summary: string; lines: [string, string, string, string, string] }> = [
  {
    title: "Bunny and the Yellow Feather",
    summary: "Bunny finds a yellow feather on the garden path. Pip is missing one, so Bunny carries it back and the two friends sit together.",
    lines: [
      "Bunny wakes up in the garden and sees a yellow feather.",
      "He hops along the path with the feather held in his paws.",
      "Pip flies down, and Bunny waves the feather hello.",
      "Bunny looks closely and sees it matches Pip's wing.",
      "Bunny gives it back, and the friends sit in the warm grass.",
    ],
  },
  {
    title: "Momo's Quiet Picnic",
    summary: "Momo sets a picnic under the trees. The cloth slips away, and Lulu hops it back before everyone shares a pear.",
    lines: [
      "Momo sits still and smooths a picnic cloth.",
      "A breeze walks the cloth down the garden path.",
      "Lulu waves both ears and hops after it.",
      "Bunny looks under a bush and finds the last corner.",
      "The friends sit down and share one sweet pear.",
    ],
  },
  {
    title: "Lulu's Lost Ribbon",
    summary: "Lulu's ribbon catches on a flower. Bunny lifts it free with his paws, and Pip sings while they rest.",
    lines: [
      "Lulu notices her ribbon is gone.",
      "She hops beside Bunny as they search the path.",
      "Pip waves a wing toward the yellow flower.",
      "Bunny looks at the ribbon and lifts it gently.",
      "Lulu ties it again, and everyone sits to listen to Pip.",
    ],
  },
  {
    title: "Pip's Garden Song",
    summary: "Pip wants to sing for the garden. The friends each find a quiet spot, and the song ends with a shared smile.",
    lines: [
      "Pip practices a tiny song on a low branch.",
      "Bunny hops closer so he can hear every note.",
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
    id: `bunny-${dayKey}-${stage}`,
    dayKey,
    title: story.title,
    summary: story.summary,
    description: `${story.summary}\n\nA landscape kids episode made on this desk. Nothing is uploaded.`,
    tags: ["kids animation", "Bunny", "garden", story.title],
    stage,
    width: KIDS_WIDTH,
    height: KIDS_HEIGHT,
    fps: KIDS_FPS,
    frames: spec.frames,
    seconds: spec.seconds,
    upload: false,
    characters: [CHARACTERS.bunny, CHARACTERS.pip, CHARACTERS.momo, CHARACTERS.lulu],
    environment: GARDEN,
    scenes,
    narration,
    validatedStages: [],
  };
}

/** A Hindi story episode. Frames and seconds are estimates until the laptop narrates it. */
export function composeStoryEpisode(dayKey: string, story: StoryPlan): KidsEpisodePlan {
  const seconds = Math.round(estimateStorySeconds(story) * 1000) / 1000;
  const scenes: ScenePlan[] = story.scenes.map((scene) => ({
    action: "story",
    narration: scene.lines.map((line) => line.text).join(" "),
    seconds: Math.round((seconds / story.scenes.length) * 1000) / 1000,
    camera: `${scene.place} (${scene.time})`,
  }));
  const cast = CAST_IDS.filter((who) => story.scenes.some((scene) => scene.cast.includes(who)));
  return {
    id: `kids-${dayKey}-${story.id}`.slice(0, 120),
    dayKey,
    title: story.titleEn,
    titleHi: story.titleHi,
    summary: story.summaryEn,
    description: `${story.titleHi}\n${story.summaryHi}\n\n${story.summaryEn}\n\nMoral: ${story.moralEn}\nAn original Hindi kids episode made on this desk. Nothing is uploaded.`,
    tags: ["kids animation", "Hindi", "बच्चों की कहानी", ...cast.map((who) => ENGLISH_NAMES[who]), story.theme],
    stage: "story",
    width: KIDS_WIDTH,
    height: KIDS_HEIGHT,
    fps: KIDS_FPS,
    frames: Math.round(seconds * KIDS_FPS),
    seconds,
    upload: false,
    characters: cast.map((who) => CHARACTERS[who]),
    environment: GARDEN,
    scenes,
    narration: story.scenes.flatMap((scene) => scene.lines.map((line) => line.text)).join("\n"),
    validatedStages: [],
    story,
    language: "hi",
    engine: "studio",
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
