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

function titleFor(topic: string, angle: Angle) {
  const compact = topic.replace(/\s+/g, " ").trim();
  const clipped = compact.length > 62 ? `${compact.slice(0, 61).trim()}…` : compact;
  if (angle === "misconception") return `Check the claim: ${clipped}`.slice(0, 90);
  if (angle === "limitation") return `What ${clipped} does not prove`.slice(0, 90);
  if (angle === "comparison") return `${clipped}: source versus recap`.slice(0, 90);
  if (angle === "worked_example") return `One check for ${clipped}`.slice(0, 90);
  return `How to examine ${clipped}`.slice(0, 90);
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
  const note = condense(sourceNotes, 160);
  const scenes = automatic ? viewerScenes(angle, topic, niche) : scenesFor(angle, topic, niche, note);
  const narration = scenes.map((scene) => scene.narration).join(" ");
  const identity = contentIdentity(narration);
  const brief: TopicBrief = {
    topic,
    niche,
    angle,
    sourceNote: sourceNotes,
    claimBoundary: "The spoken claim stays inside the topic. No extra statistics were added.",
  };
  const title = titleFor(topic, angle);
  const description = [
    automatic ? `A short explanation of ${topic}.` : `A careful look at ${topic} for the ${niche} channel.`,
    automatic ? brief.claimBoundary : `Source note used in the narration: ${note}`,
    automatic ? AI_DISCLOSURE : brief.claimBoundary,
    automatic ? "#Shorts" : AI_DISCLOSURE,
    ...(automatic ? [] : ["#Shorts"]),
  ].join("\n\n");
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

function viewerScenes(angle: Angle, topic: string, niche: string): Scene[] {
  const opener = sceneOpen(angle, topic);
  const check = sceneCheck(angle);
  return [
    {
      kicker: niche,
      heading: opener.heading,
      body: topic,
      narration: opener.narration,
    },
    {
      kicker: "Hook",
      heading: "The question worth asking",
      body: topic,
      narration: `The useful question in ${topic} is what you can point to, and what you still cannot.`,
    },
    {
      kicker: "Check",
      heading: check.heading,
      body: check.body,
      narration: check.narration,
    },
    {
      kicker: "Boundary",
      heading: "What this does not prove",
      body: "No new numbers. No promise of views, income, or official approval.",
      narration: "This does not add numbers the topic did not contain, and it does not promise views, income, or that a platform will approve the video.",
    },
    {
      kicker: "Disclosure",
      heading: "Made with AI tools",
      body: "Synthetic voice. Generated frames.",
      narration: "This short uses AI-assisted writing, a synthetic voice, and visuals generated on this computer.",
    },
  ];
}

function scenesFor(angle: Angle, topic: string, niche: string, note: string): Scene[] {
  const opener = sceneOpen(angle, topic);
  return [
    {
      kicker: niche,
      heading: opener.heading,
      body: topic,
      narration: opener.narration,
    },
    {
      kicker: "Your note",
      heading: "Only what you supplied",
      body: note,
      narration: `Your note says: ${note}`,
    },
    {
      kicker: "Check",
      heading: sceneCheck(angle).heading,
      body: sceneCheck(angle).body,
      narration: sceneCheck(angle).narration,
    },
    {
      kicker: "Boundary",
      heading: "What this does not prove",
      body: "No new numbers. No promise of views, income, or official approval.",
      narration:
        "This does not add numbers you did not supply, and it does not promise views, income, or that a platform will approve the video.",
    },
    {
      kicker: "Disclosure",
      heading: "Made with AI tools",
      body: "Synthetic voice. Generated frames. Owner-supplied note.",
      narration: "This short uses AI-assisted writing, a synthetic voice, and visuals generated on this computer.",
    },
  ];
}

function sceneOpen(angle: Angle, topic: string) {
  if (angle === "misconception") {
    return {
      heading: "Do not stop at the headline",
      narration: `The headline version of ${topic} is not the check. Separate the claim you can point to from the slogan around it.`,
    };
  }
  if (angle === "worked_example") {
    return {
      heading: "One case, checked slowly",
      narration: `Take one case of ${topic}. Walk the observation once before you turn it into a general rule.`,
    };
  }
  if (angle === "limitation") {
    return {
      heading: "Name the limit first",
      narration: `Start ${topic} by saying what a single observation cannot settle.`,
    };
  }
  if (angle === "comparison") {
    return {
      heading: "Source beside the recap",
      narration: `Put the original source for ${topic} next to the recap, and keep only the words that survive both.`,
    };
  }
  return {
    heading: "Name the mechanism",
    narration: `For ${topic}, name the input, the constraint, and the output before you give advice.`,
  };
}

function sceneCheck(angle: Angle) {
  if (angle === "misconception") {
    return {
      heading: "What would change your mind",
      body: "Write the observation that would make the headline false.",
      narration: "Write down the observation that would make the headline false. If you cannot, the Short is not ready.",
    };
  }
  if (angle === "worked_example") {
    return {
      heading: "Trace one step",
      body: "Say what you looked at, what you expected, and what the note actually shows.",
      narration: "Say what you looked at, what you expected, and what the note actually shows. Leave every missing fact unknown.",
    };
  }
  if (angle === "limitation") {
    return {
      heading: "Keep the claim small",
      body: "A note about one case does not become a rule for every case.",
      narration: "A note about one case does not become a rule for every case. Say the limit out loud.",
    };
  }
  if (angle === "comparison") {
    return {
      heading: "Keep the overlap",
      body: "If the recap adds a number the source does not have, drop the number.",
      narration: "If a recap adds a number the source does not have, drop the number and say it is unknown.",
    };
  }
  return {
    heading: "Three parts",
    body: "Input, constraint, output. If the constraint is missing, stop.",
    narration: "If you cannot name the constraint, you do not have the mechanism yet. Stop there instead of filling the gap.",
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
