export const KIDS_WIDTH = 1920;
export const KIDS_HEIGHT = 1080;
export const KIDS_FPS = 24;

export const KIDS_STAGES = ["preview", "thirty", "chapter", "five", "feature"] as const;
export type KidsStage = (typeof KIDS_STAGES)[number];

export const STAGE_SPEC: Record<KidsStage, { frames: number; seconds: number; label: string }> = {
  preview: { frames: 48, seconds: 2, label: "2-second preview" },
  thirty: { frames: 720, seconds: 30, label: "30-second test" },
  chapter: { frames: 3 * 60 * 24, seconds: 180, label: "3-minute chapter" },
  five: { frames: 5 * 60 * 24, seconds: 300, label: "5-minute episode" },
  feature: { frames: 8 * 60 * 24, seconds: 480, label: "8-minute episode" },
};

export type CharacterSpec = {
  id: "benny" | "pip" | "momo" | "lulu";
  name: string;
  kind: string;
  colors: Record<string, [number, number, number, number]>;
};

export const CHARACTERS: Record<CharacterSpec["id"], CharacterSpec> = {
  benny: {
    id: "benny",
    name: "Benny",
    kind: "baby elephant",
    colors: {
      skin: [0.63, 0.7, 0.76, 1],
      inner_ear: [0.86, 0.62, 0.66, 1],
      eye_white: [0.95, 0.95, 0.93, 1],
      eye: [0.08, 0.08, 0.09, 1],
    },
  },
  pip: {
    id: "pip",
    name: "Pip",
    kind: "yellow bird",
    colors: {
      body: [0.95, 0.82, 0.2, 1],
      beak: [0.92, 0.45, 0.15, 1],
      eye: [0.08, 0.08, 0.09, 1],
    },
  },
  momo: {
    id: "momo",
    name: "Momo",
    kind: "panda",
    colors: {
      fur: [0.93, 0.93, 0.9, 1],
      patch: [0.08, 0.08, 0.08, 1],
      eye: [0.05, 0.05, 0.05, 1],
    },
  },
  lulu: {
    id: "lulu",
    name: "Lulu",
    kind: "rabbit",
    colors: {
      fur: [0.94, 0.86, 0.74, 1],
      nose: [0.9, 0.55, 0.58, 1],
      eye: [0.08, 0.08, 0.09, 1],
    },
  },
};

export const GARDEN = {
  id: "garden",
  name: "Garden",
  colors: {
    ground: [0.34, 0.58, 0.28, 1],
    path: [0.72, 0.58, 0.36, 1],
    bark: [0.45, 0.3, 0.18, 1],
    leaf: [0.22, 0.55, 0.24, 1],
    flower: [0.95, 0.78, 0.18, 1],
    sky: [0.55, 0.78, 0.95, 1],
  },
} as const;

export function nextStage(stage: KidsStage): KidsStage | null {
  const index = KIDS_STAGES.indexOf(stage);
  return KIDS_STAGES[index + 1] ?? null;
}
