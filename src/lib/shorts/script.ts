import { createHash } from "crypto";
import { AI_DISCLOSURE, ANGLES, type Angle, type Scene, type TopicBrief } from "./types";

const STOP = new Set(
  "a an the of and to in on for with this that is are was were be as at by from or if it its your you we our not".split(
    " ",
  ),
);

const PROHIBITED: Array<{ re: RegExp; reason: string }> = [
  {
    re: /\b(child|children|minor|minors|underage|preteen|toddler)\b.{0,48}\b(sex|sexual|nude|naked|porn|explicit)\b/i,
    reason: "Sexual content involving minors is prohibited.",
  },
  {
    re: /\b(sex|sexual|nude|naked|porn)\b.{0,48}\b(child|children|minor|minors|underage|preteen)\b/i,
    reason: "Sexual content involving minors is prohibited.",
  },
  { re: /\b(porn|explicit sex|nude scene)\b/i, reason: "Sexual content is outside this pilot." },
  {
    re: /\b(how to|make|build|cook)\b.{0,40}\b(bomb|explosive|meth|fentanyl)\b/i,
    reason: "Instructions for weapons or illegal drugs are prohibited.",
  },
  {
    re: /\b(phishing|steal passwords|carding|credential stuffing)\b/i,
    reason: "Fraud and credential-theft topics are prohibited.",
  },
  {
    re: /\b(guaranteed income|get rich quick|risk[- ]free profit|financial miracle)\b/i,
    reason: "Misleading income claims are prohibited.",
  },
  {
    re: /\b(cure cancer|miracle cure|guaranteed weight loss)\b/i,
    reason: "Misleading health claims are prohibited.",
  },
];

const CLICKBAIT = /\b(you won'?t believe|shocking|they don'?t want you|gone wrong|100%|guaranteed)\b/i;

export function contentWords(value: string) {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9\s]/g, " ")
    .split(/\s+/)
    .filter((word) => word.length > 2 && !STOP.has(word));
}

export function jaccard(left: string, right: string) {
  const a = new Set(contentWords(left));
  const b = new Set(contentWords(right));
  if (a.size === 0 || b.size === 0) return 0;
  let shared = 0;
  for (const word of a) if (b.has(word)) shared += 1;
  return shared / (a.size + b.size - shared);
}

export function contentIdentity(narration: string) {
  const normalized = narration.toLowerCase().replace(/\s+/g, " ").trim();
  return createHash("sha256").update(normalized).digest("hex");
}

function condense(note: string, max = 320) {
  const clean = note.replace(/\s+/g, " ").trim();
  if (clean.length <= max) return clean;
  const sliced = clean.slice(0, max);
  const end = sliced.lastIndexOf(" ");
  return `${(end > 80 ? sliced.slice(0, end) : sliced).trim()}.`;
}

function titleFor(topic: string) {
  const compact = topic.replace(/\s+/g, " ").trim();
  const clipped = compact.length > 78 ? `${compact.slice(0, 77).trim()}…` : compact;
  return clipped.charAt(0).toUpperCase() + clipped.slice(1);
}

export function internalSourceNote(topic: string) {
  const subject = topic.replace(/\s+/g, " ").trim();
  return `${subject}. Walk through one plain explanation, then stop. Leave out any number or name that this topic does not already contain.`;
}

export function isAutomaticNote(topic: string, sourceNotes: string) {
  return sourceNotes.replace(/\s+/g, " ").trim() === internalSourceNote(topic);
}

export function composeScript(input: {
  topic: string;
  niche: string;
  sourceNotes: string;
  angle?: Angle | null;
}) {
  const topic = input.topic.replace(/\s+/g, " ").trim();
  const niche = input.niche.replace(/\s+/g, " ").trim();
  const sourceNotes = input.sourceNotes.replace(/\s+/g, " ").trim();
  const blocked = PROHIBITED.find((rule) => rule.re.test(`${topic} ${sourceNotes}`));
  if (blocked) return { ok: false as const, reason: blocked.reason };
  if (CLICKBAIT.test(topic) || CLICKBAIT.test(sourceNotes)) {
    return { ok: false as const, reason: "The title material reads as misleading clickbait. Rewrite it as a plain claim." };
  }
  if (topic.length < 12) {
    return { ok: false as const, reason: "The topic needs a specific subject, at least 12 characters." };
  }
  if (sourceNotes.length < 40) {
    return {
      ok: false as const,
      reason: "Add at least 40 characters of your own observation or source note. The pilot will not invent facts to fill a Short.",
    };
  }
  if (contentWords(topic).join(" ") === contentWords(sourceNotes).join(" ")) {
    return { ok: false as const, reason: "The source note repeats the topic. Add the observation that makes this Short different." };
  }
  const automatic = isAutomaticNote(topic, sourceNotes);
  const angle = input.angle && ANGLES.includes(input.angle) ? input.angle : pickAngle(topic, sourceNotes);
  const observation = automatic ? null : audienceObservation(sourceNotes);
  const scenes = everydayScenes(topic, observation);
  const narration = scenes.map((scene) => scene.narration).join(" ");
  const identity = contentIdentity(narration);
  const brief: TopicBrief = {
    topic,
    niche,
    angle,
    sourceNote: sourceNotes,
    claimBoundary: "The spoken claim stays inside established everyday science. No extra statistics were added.",
  };
  const title = titleFor(topic);
  const description = [`Everyday Why. ${title}`, scenes[0]?.narration || title, brief.claimBoundary, AI_DISCLOSURE, "#Shorts"].join("\n\n");
  const tags = uniqueTags(["Shorts", niche, ...contentWords(topic).slice(0, 4), angle.replace("_", " ")]);
  return {
    ok: true as const,
    angle,
    title,
    description,
    tags,
    scenes,
    narration,
    disclosure: AI_DISCLOSURE,
    contentIdentity: identity,
    brief,
  };
}

function pickAngle(topic: string, note: string): Angle {
  const hash = createHash("sha256").update(`${topic}\n${note}`).digest()[0] ?? 0;
  return ANGLES[hash % ANGLES.length] ?? "mechanism";
}

const INSTRUCTION = /your note says|only what you supplied|walk through|leave out any number|this short uses ai-assisted|made with ai tools|do not narrate|production instruction/i;

function audienceObservation(note: string) {
  const clean = condense(note, 160);
  if (clean.length < 40 || INSTRUCTION.test(clean)) return null;
  return /[.!?]$/.test(clean) ? clean : `${clean}.`;
}

function scene(motif: string, heading: string, narration: string): Scene {
  return { kicker: motif, heading, body: heading, narration };
}

function everydayScenes(topic: string, observation: string | null): Scene[] {
  const known = knownScience(topic);
  if (known) {
    if (!observation) return known;
    const next = known.slice();
    next[3] = scene(known[3]?.kicker || "motion", "What you can see", observation);
    return next;
  }
  return conservativeScenes(topic, observation);
}

function questionLine(topic: string) {
  const compact = topic.replace(/\s+/g, " ").trim().replace(/[.?!]+$/, "");
  return `${compact.charAt(0).toUpperCase()}${compact.slice(1)}?`;
}

function knownScience(topic: string): Scene[] | null {
  const text = topic.toLowerCase();
  const question = questionLine(topic);
  if (/\bkettle\b|\blid\b/.test(text) && /rattl|boil|steam/.test(text)) {
    return [
      scene("heat", "Steam", "That rattle is steam looking for a way out."),
      scene("heat", "The question", question),
      scene("water", "Steam needs room", "As water becomes steam, the vapor needs more room than the liquid did."),
      scene("heat", "The loose lid", "The steam presses on the loose lid until a gap opens and some vapor escapes."),
      scene("heat", "The payoff", "Each rattle is the lid lifting and settling as that steam gets out."),
    ];
  }
  if (/sky/.test(text) && /blue/.test(text)) {
    return [
      scene("sky", "Not a paint", "The sky is not blue because space is painted blue."),
      scene("sky", "The question", question),
      scene("light", "Scattering", "Sunlight is a mix of colors, and air scatters the shorter blue light more than the longer red light."),
      scene("sky", "What reaches you", "When you look away from the sun, you mostly see that scattered blue light."),
      scene("light", "The payoff", "The blue is the sunlight the air has spread across the sky."),
    ];
  }
  if (/\bice\b/.test(text) && /float/.test(text)) {
    return [
      scene("water", "It stays up", "Ice stays on top of water, and that is a clue about its shape."),
      scene("water", "The question", question),
      scene("water", "More room", "When water freezes, its molecules lock into an open structure that takes up more room."),
      scene("water", "Lighter for its size", "The same amount of water is lighter for its size as ice than as liquid, so the solid rises."),
      scene("water", "The payoff", "Ice floats because the frozen structure is less dense than the water around it."),
    ];
  }
  if (/mirror|reflection/.test(text)) {
    return [
      scene("light", "The bounce", "A mirror does not store your face. It sends the light back."),
      scene("light", "The question", question),
      scene("light", "Smooth metal", "The backing is smooth enough that incoming light bounces off at an even angle instead of scattering."),
      scene("light", "Your eyes", "Those bounced rays enter your eyes, and your brain reads them as a scene in front of you."),
      scene("light", "The payoff", "The reflection is redirected light, not a picture stored in the glass."),
    ];
  }
  if (/thunder|lightning/.test(text)) {
    return [
      scene("light", "The flash", "The flash and the rumble leave at the same moment, but they do not arrive together."),
      scene("light", "The question", question),
      scene("light", "Light first", "Light crosses the air far faster than sound does, so you see the lightning first."),
      scene("sound", "Sound later", "The thunder is the sound of that same discharge, reaching you after the flash."),
      scene("sound", "The payoff", "A longer wait means the storm is farther away. The flash and the rumble are one event."),
    ];
  }
  if (/rainbow/.test(text)) {
    return [
      scene("light", "The arc", "A rainbow is sunlight being sorted into colors."),
      scene("light", "The question", question),
      scene("water", "The drops", "Sunlight enters water drops in the air, bends, and reflects inside them."),
      scene("light", "The colors", "Different colors bend by different amounts, so they leave the drop in a spread."),
      scene("light", "The payoff", "You see the arc where those spread colors reach your eyes."),
    ];
  }
  if (/breath/.test(text) && /cold|winter|see|visible|fog/.test(text)) {
    return [
      scene("body", "The cloud", "That little cloud in front of your face is water, not smoke."),
      scene("body", "The question", question),
      scene("body", "Warm air", "The air you breathe out is warm and carries invisible water vapor."),
      scene("water", "It cools", "Cold air cools that vapor until some of it becomes tiny liquid droplets."),
      scene("water", "The payoff", "Those droplets scatter light, so your breath becomes visible."),
    ];
  }
  if (/metal/.test(text) && /cold|colder|cool/.test(text)) {
    return [
      scene("earth", "The surprise", "The metal and the room can be the same temperature while the metal feels colder."),
      scene("earth", "The question", question),
      scene("heat", "Heat leaves", "Your skin is warmer than the room, and heat flows from your skin into whatever you touch."),
      scene("earth", "Metal conducts", "Metal carries that heat away faster than wood, cloth, or air."),
      scene("heat", "The payoff", "The metal feels colder because it pulls heat from your hand more quickly."),
    ];
  }
  return null;
}

function conservativeScenes(topic: string, observation: string | null): Scene[] {
  const question = /^why\b/i.test(topic) ? topic.charAt(0).toUpperCase() + topic.slice(1) : `What is actually going on with ${topic}?`;
  return [
    scene("motion", "Look closer", "There is a real cause here, and it is smaller than the mystery first sounds."),
    scene("motion", "The question", `${question.replace(/[.?!]$/, "")}.`),
    scene("earth", "The visible part", observation || "Start with the part you can see or feel. That observation is the clue."),
    scene("motion", "The change", "The cause is the physical change that produces what you notice. Where that cause is not settled, this short stops."),
    scene("light", "The payoff", "Keep the part you can check. A tidy ending is not a reason to add a cause."),
  ];
}

function uniqueTags(values: string[]) {
  const seen = new Set<string>();
  const tags: string[] = [];
  for (const value of values) {
    const tag = value.trim().slice(0, 30);
    const key = tag.toLowerCase();
    if (!tag || seen.has(key)) continue;
    seen.add(key);
    tags.push(tag);
    if (tags.length === 8) break;
  }
  return tags;
}

export function repetitiveAgainst(narration: string, previous: string[], threshold = 0.72) {
  let highest = 0;
  for (const item of previous) {
    highest = Math.max(highest, jaccard(narration, item));
    if (highest >= threshold) {
      return { repetitive: true, score: highest };
    }
  }
  return { repetitive: false, score: highest };
}
