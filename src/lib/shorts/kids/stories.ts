import { KITS, TRIALS, type RoleId, type StoryKit, type TemplateLine, type TemplateScene, type Trial } from "./story-kits";
import { pilotStory, PILOT_STORY_ID } from "./story-pilot";
import {
  CAST_IDS,
  estimateStorySeconds,
  MAX_EPISODE_SECONDS,
  MIN_EPISODE_SECONDS,
  validateStory,
  type CastId,
  type Mark,
  type StoryLine,
  type StoryPlan,
  type StoryScene,
} from "./story-types";

export { pilotStory, PILOT_STORY_ID };

export const HINDI_NAMES: Record<CastId, string> = { bunny: "बनी", pip: "पिप", momo: "मोमो", lulu: "लूलू" };
export const ENGLISH_NAMES: Record<CastId, string> = { bunny: "Bunny", pip: "Pip", momo: "Momo", lulu: "Lulu" };
export const FEMININE: Record<CastId, boolean> = { bunny: false, pip: false, momo: false, lulu: true };

/** Generated stories aim for six minutes so the laptop's measured narration lands inside five to seven. */
export const TARGET_SECONDS = 365;
const UPPER_SECONDS = 420;

function hash(text: string) {
  let value = 2166136261;
  for (const char of text) {
    value ^= char.charCodeAt(0);
    value = Math.imul(value, 16777619) >>> 0;
  }
  return value >>> 0;
}

function seeded(seed: number) {
  let state = seed || 1;
  return () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 4294967296;
  };
}

function shuffle<T>(items: T[], random: () => number) {
  const copy = [...items];
  for (let index = copy.length - 1; index > 0; index -= 1) {
    const pick = Math.floor(random() * (index + 1));
    [copy[index], copy[pick]] = [copy[pick], copy[index]];
  }
  return copy;
}

type Roles = { H: CastId; S?: CastId };

export function fillTemplate(text: string, roles: Roles) {
  return text
    .replace(/\{([HS]):([^|}]*)\|([^}]*)\}/g, (_match, role: "H" | "S", masculine: string, feminine: string) => {
      const who = roles[role];
      if (!who) throw new Error(`The story line needs a ${role} role.`);
      return FEMININE[who] ? feminine : masculine;
    })
    .replace(/\{([HS])\}/g, (_match, role: "H" | "S") => {
      const who = roles[role];
      if (!who) throw new Error(`The story line needs a ${role} role.`);
      return HINDI_NAMES[who];
    });
}

function role(id: RoleId, roles: Roles): CastId {
  if (id === "H") return roles.H;
  if (id === "S") {
    if (!roles.S) throw new Error("This story line needs a solver.");
    return roles.S;
  }
  return id;
}

function resolveLine(line: TemplateLine, roles: Roles): StoryLine {
  const speaker = line.sp === "narrator" || line.sp === "tree" ? line.sp : role(line.sp, roles);
  const resolved: StoryLine = { speaker, text: fillTemplate(line.t, roles), emotion: line.e };
  if (line.g) resolved.gesture = line.g;
  if (line.sfx) resolved.sfx = line.sfx;
  if (line.look) resolved.look = line.look === "camera" || line.look === "tree" ? line.look : role(line.look, roles);
  if (line.focus) resolved.focus = line.focus === "tree" ? "tree" : role(line.focus, roles);
  if (line.mv) resolved.moves = line.mv.map((move) => ({ who: move.who === "all" ? "all" : role(move.who, roles), action: move.action, ...(move.to ? { to: move.to } : {}) }));
  return resolved;
}

function resolveScene(template: TemplateScene, roles: Roles, index: number): StoryScene {
  const cast: CastId[] = [...CAST_IDS];
  const marks: Partial<Record<CastId, Mark>> = {};
  for (const id of cast) {
    if (template.marks === "enter") marks[id] = "offLeft";
    else if (template.marks === "hero") marks[id] = id === roles.H ? "center" : "offLeft";
    else marks[id] = "formation";
  }
  const scene: StoryScene = {
    id: `s${String(index + 1).padStart(2, "0")}-${template.key}`,
    place: template.place,
    time: template.time,
    mood: template.mood,
    cast,
    marks,
    lines: template.lines.map((line) => resolveLine(line, roles)),
  };
  if (template.tree) scene.tree = template.tree;
  if (template.weather) scene.weather = template.weather;
  return scene;
}

export function kitStory(kit: StoryKit, hero: CastId, trials: Array<{ trial: Trial; solver: CastId }>): StoryPlan {
  const templates: Array<{ scene: TemplateScene; roles: Roles }> = [
    ...kit.opening.map((scene) => ({ scene, roles: { H: hero } })),
    ...trials.map(({ trial, solver }) => ({ scene: trial.scene, roles: { H: hero, S: solver } })),
    ...kit.finale.map((scene) => ({ scene, roles: { H: hero } })),
  ];
  const scenes = templates.map(({ scene, roles }, index) => resolveScene(scene, roles, index));
  const english = (text: string) => text.split("{EN}").join(ENGLISH_NAMES[hero]);
  const signature = [kit.id, hero, ...trials.map(({ trial, solver }) => `${trial.id}:${solver}`)].join("|");
  return {
    id: `${kit.id}-${hero}-${hash(signature).toString(36).slice(0, 6)}`,
    kind: "generated",
    theme: kit.theme,
    hero,
    titleEn: english(kit.titleEn),
    titleHi: fillTemplate(kit.titleHi, { H: hero }),
    summaryEn: english(kit.summaryEn),
    summaryHi: fillTemplate(kit.summaryHi, { H: hero }),
    moralEn: kit.moralEn,
    moralHi: kit.moralHi,
    language: "hi",
    scenes,
  };
}

/**
 * An original story for the day. The same day key always gives the same story, and a
 * story id already in `used` is skipped so the channel does not repeat itself.
 */
export function generateStory(dayKey: string, used: Iterable<string> = []): StoryPlan {
  const taken = new Set(used);
  for (let attempt = 0; attempt < 64; attempt += 1) {
    const random = seeded(hash(`${dayKey}#${attempt}`));
    const kit = KITS[Math.floor(random() * KITS.length)];
    const hero = random() < 0.5 && kit.heroes.includes("bunny") ? "bunny" : kit.heroes[Math.floor(random() * kit.heroes.length)];
    const usable = shuffle(TRIALS.filter((trial) => trial.solvers.some((solver) => solver !== hero)), random);
    const chosen: Array<{ trial: Trial; solver: CastId }> = [];
    let story = kitStory(kit, hero, chosen);
    for (const trial of usable) {
      if (estimateStorySeconds(story) >= TARGET_SECONDS) break;
      const options = trial.solvers.filter((solver) => solver !== hero);
      const solver = options[Math.floor(random() * options.length)];
      const next = kitStory(kit, hero, [...chosen, { trial, solver }]);
      if (estimateStorySeconds(next) > UPPER_SECONDS) break;
      chosen.push({ trial, solver });
      story = next;
    }
    if (taken.has(story.id)) continue;
    if (validateStory(story).length === 0) return story;
  }
  throw new Error("No new story could be put together for today. Nothing was queued.");
}

/** The first daily run uses the pilot. After that, a new generated story each day. */
export function storyForDay(dayKey: string, used: Iterable<string> = []): StoryPlan {
  const taken = new Set(used);
  if (!taken.has(PILOT_STORY_ID)) return pilotStory();
  return generateStory(dayKey, taken);
}

export function storyBounds() {
  return { min: MIN_EPISODE_SECONDS, max: MAX_EPISODE_SECONDS, target: TARGET_SECONDS };
}
