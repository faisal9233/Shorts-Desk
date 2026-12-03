import { createHash } from "crypto";
import { instructionLeak, lessonForTopic } from "./lessons";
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

function titleFor(topic: string) {
  const compact = topic.replace(/\s+/g, " ").trim();
  const clipped = compact.length > 78 ? `${compact.slice(0, 77).trim()}…` : compact;
  return clipped.charAt(0).toUpperCase() + clipped.slice(1);
}

export function internalSourceNote(topic: string) {
  return `everyday-why-auto:${topic.replace(/\s+/g, " ").trim()}`;
}

export function isAutomaticNote(topic: string, sourceNotes: string) {
  const note = sourceNotes.replace(/\s+/g, " ").trim();
  return note === internalSourceNote(topic) || note.startsWith("everyday-why-auto:") || instructionLeak(note);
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
  const angle = input.angle && ANGLES.includes(input.angle) ? input.angle : pickAngle(topic, sourceNotes);
  const lesson = lessonForTopic(topic);
  if (!lesson) {
    return {
      ok: false as const,
      reason: "This topic does not have illustrated scenes yet. No text card was rendered.",
    };
  }
  const scenes = lesson.map(toScene);
  const narration = scenes.map((item) => item.narration).join(" ");
  if (instructionLeak(narration) || scenes.some((item) => instructionLeak(`${item.heading} ${item.body}`))) {
    return { ok: false as const, reason: "The script still contained a production instruction. No video was made." };
  }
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

function toScene(item: { visual: string; stage: number; kicker: string; heading: string; narration: string }): Scene {
  return {
    kicker: item.kicker,
    heading: item.heading,
    body: item.heading,
    narration: item.narration,
    visual: item.visual,
    stage: item.stage,
  };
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
