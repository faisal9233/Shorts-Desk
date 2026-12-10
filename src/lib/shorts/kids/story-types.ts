/**
 * The long-form kids story contract. The desk writes it into episode.json and the
 * laptop's Python pipeline reads the same fields (python/shorts_worker/kids/timeline.py).
 * Timing is NOT decided here: the laptop measures every spoken Hindi line and builds
 * the timeline from the real narration lengths.
 */

export const CAST_IDS = ["bunny", "pip", "momo", "lulu"] as const;
export type CastId = (typeof CAST_IDS)[number];
export type Speaker = "narrator" | CastId | "tree";

export const EMOTIONS = ["happy", "sad", "surprised", "worried", "excited", "calm", "curious", "proud", "scared"] as const;
export type Emotion = (typeof EMOTIONS)[number];

export const GESTURES = ["wave", "nod", "jump", "point", "cheer", "shake", "think", "clap", "bow"] as const;
export type Gesture = (typeof GESTURES)[number];

export const MOVE_ACTIONS = ["walk", "run", "hop", "fly", "sit", "stand", "turn"] as const;
export type MoveAction = (typeof MOVE_ACTIONS)[number];

export const MARKS = ["offLeft", "left", "centerLeft", "center", "centerRight", "right", "offRight", "back", "tree", "formation"] as const;
export type Mark = (typeof MARKS)[number];

export const PLACES = ["garden", "forest", "river", "meadow", "magic_tree"] as const;
export type Place = (typeof PLACES)[number];

export type TimeOfDay = "morning" | "day" | "evening" | "night";
export type Mood = "gentle" | "adventure" | "tense" | "magic" | "joy" | "night";
export type Sfx = "whoosh" | "splash" | "chime" | "sparkle" | "rustle" | "crunch" | "pop" | "thunder" | "rain" | "cheer";

export type StoryMove = { who: CastId | "all"; action: MoveAction; to?: Mark };

export type StoryLine = {
  speaker: Speaker;
  text: string;
  emotion?: Emotion;
  gesture?: Gesture;
  look?: Speaker | "camera";
  focus?: CastId | "tree";
  moves?: StoryMove[];
  sfx?: Sfx;
};

export type StoryScene = {
  id: string;
  place: Place;
  time: TimeOfDay;
  mood: Mood;
  cast: CastId[];
  marks: Partial<Record<CastId, Mark>>;
  tree?: "dull" | "reviving" | "glowing";
  weather?: "clear" | "rain";
  lines: StoryLine[];
};

export type StoryPlan = {
  id: string;
  kind: "pilot" | "generated";
  theme: string;
  hero: CastId;
  titleEn: string;
  titleHi: string;
  summaryEn: string;
  summaryHi: string;
  moralEn: string;
  moralHi: string;
  language: "hi";
  scenes: StoryScene[];
};

/** Hindi speech from the Piper Hindi voices runs close to 12.5 characters a second (measured on the pilot: 4,093 characters in 324.5 s). */
export const HINDI_CHARS_PER_SECOND = 12.4;
export const LINE_GAP_SECONDS = 0.55;
export const SCENE_LEAD_SECONDS = 1.6;
export const SCENE_TAIL_SECONDS = 1.0;
export const TITLE_SECONDS = 5.0;
export const END_SECONDS = 6.0;

export const MIN_EPISODE_SECONDS = 300;
export const MAX_EPISODE_SECONDS = 600;

export function estimateStorySeconds(story: Pick<StoryPlan, "scenes">) {
  let seconds = TITLE_SECONDS + END_SECONDS;
  for (const scene of story.scenes) {
    seconds += SCENE_LEAD_SECONDS + SCENE_TAIL_SECONDS;
    for (const line of scene.lines) {
      seconds += [...line.text].length / HINDI_CHARS_PER_SECOND + LINE_GAP_SECONDS;
    }
  }
  return Math.round(seconds * 10) / 10;
}

export function storyLineCount(story: Pick<StoryPlan, "scenes">) {
  return story.scenes.reduce((sum, scene) => sum + scene.lines.length, 0);
}

const DEVANAGARI = /[ऀ-ॿ]/;

/** Every spoken line must be Hindi in Devanagari. An English line is a bug, not a fallback. */
export function validateStory(story: StoryPlan) {
  const problems: string[] = [];
  if (!story.scenes.length) problems.push("The story has no scenes.");
  if (!DEVANAGARI.test(story.titleHi)) problems.push("The Hindi title is not in Devanagari.");
  story.scenes.forEach((scene, sceneIndex) => {
    if (!PLACES.includes(scene.place)) problems.push(`Scene ${sceneIndex + 1} has an unknown place.`);
    if (!scene.lines.length) problems.push(`Scene ${sceneIndex + 1} has no lines.`);
    scene.lines.forEach((line, lineIndex) => {
      const where = `Scene ${sceneIndex + 1}, line ${lineIndex + 1}`;
      if (!line.text.trim()) problems.push(`${where} is empty.`);
      if (!DEVANAGARI.test(line.text)) problems.push(`${where} is not Hindi.`);
      if (/\{[^}]*\}/.test(line.text)) problems.push(`${where} still has a template token.`);
      if (line.speaker !== "narrator" && line.speaker !== "tree" && !scene.cast.includes(line.speaker)) {
        problems.push(`${where} is spoken by ${line.speaker}, who is not in the scene.`);
      }
      if (line.speaker === "tree" && scene.place !== "magic_tree") problems.push(`${where}: the tree only speaks beside the tree.`);
      for (const move of line.moves || []) {
        if (move.who !== "all" && !scene.cast.includes(move.who)) problems.push(`${where} moves ${move.who}, who is not in the scene.`);
        if (move.action === "fly" && move.who !== "pip" && move.who !== "all") problems.push(`${where}: only Pip can fly.`);
      }
    });
  });
  const seconds = estimateStorySeconds(story);
  if (seconds < MIN_EPISODE_SECONDS) problems.push(`The story is about ${Math.round(seconds)} seconds. Episodes need at least five minutes of real story.`);
  if (seconds > MAX_EPISODE_SECONDS) problems.push(`The story is about ${Math.round(seconds)} seconds. Episodes stay under ten minutes.`);
  return problems;
}
