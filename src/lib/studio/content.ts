import { lessonFor } from "./lessons";
import { learnPoints, type StudioTopic } from "./topics";

export const CHANNEL_NAME = "Faisal & Bunny";

/** The fixed goodbye poem that closes every video (sung on the laptop). */
export const SING_ALONG_POEM = [
  "Faisal and Bunny, here we go!",
  "Sing with us, and say hello!",
  "MooMoo the cow, and Gigi the goat,",
  "Fluffy the sheep, in her woolly coat!",
  "Sandy the camel, Star the horse,",
  "Kitty the cat comes too, of course!",
  "Dolly the duck, and Cherry the hen,",
  "Gassy the goose says hello again!",
  "Polly the parrot, Chirpy the bird,",
  "Bunny the rabbit, have you heard?",
  "We learned something new today!",
  "Faisal and Bunny, hip hip hooray!",
  "Clap your hands and sing with me,",
  "Faisal and Bunny, one, two, three!",
];

export type ScriptLine = { who: string; text: string };
export type ScriptPart = { part: string; minutes: number; lines: ScriptLine[] };
export type QuizQuestion = { question: string; choices: string[]; answer: string };
export type VideoScript = {
  topicNo: number;
  title: string;
  friend: string;
  minutes: number;
  parts: ScriptPart[];
  quiz: QuizQuestion[];
  lesson: string;
};

function friendName(topic: StudioTopic) {
  return topic.friend.split(" ")[0] || "Bunny";
}

function capital(text: string) {
  return text ? text[0].toUpperCase() + text.slice(1) : text;
}

/**
 * The 8-minute script outline for a topic. The laptop's script step can rewrite the lines,
 * but the structure, the points to teach and the timings come from here.
 */
export function writeScript(topic: StudioTopic): VideoScript {
  const points = learnPoints(topic);
  const friend = friendName(topic);
  const storyMinutes = Math.max(3.5, points.length * 0.6);
  const teach: ScriptLine[] = [];
  points.forEach((point, index) => {
    teach.push({ who: "Narrator", text: `${index === 0 ? "First" : index === points.length - 1 ? "And last" : "Next"}, Faisal and ${friend} find out about ${point}.` });
    teach.push({ who: "Faisal", text: `Look, ${friend}! ${capital(point)}!` });
    teach.push({ who: friend, text: `Wow! Let's say it together: ${point}!` });
  });
  const songLines = [];
  for (let i = 0; i < points.length; i += 2) {
    const pair = points.slice(i, i + 2).map(capital).join(", ");
    songLines.push({ who: i % 4 === 0 ? "Faisal" : friend, text: `${pair}, we learn it every day!` });
  }
  songLines.push({ who: "Faisal", text: `${topic.title}, hip hip hooray!` });

  const pool = ["a flying carpet", "a purple cow", "a talking teapot", "a square sun", "a dancing tree", "a pizza moon"];
  const quiz: QuizQuestion[] = points.slice(0, 5).map((point, index) => {
    const wrong = pool.filter((item) => !points.includes(item)).slice(index % 4, (index % 4) + 2);
    const choices = [point, ...wrong];
    const rotated = choices.slice(index % 3).concat(choices.slice(0, index % 3));
    return { question: `Question ${index + 1}. Which one did we learn about today?`, choices: rotated, answer: point };
  });
  // Every video has at least three questions, even when the topic has only one or two points.
  const extra: QuizQuestion[] = [
    { question: "Who learned with Faisal today?", choices: [topic.friend, "a purple cow", "a talking teapot"], answer: topic.friend },
    { question: "What was today's video about?", choices: ["a flying carpet", topic.title, "a pizza moon"], answer: topic.title },
  ];
  while (quiz.length < 3) {
    const next = extra.shift()!;
    quiz.push({ ...next, question: `Question ${quiz.length + 1}. ${next.question}` });
  }

  const parts: ScriptPart[] = [
    { part: "Title", minutes: 0.25, lines: [{ who: "Narrator", text: `${topic.title}! With ${CHANNEL_NAME}!` }] },
    {
      part: "Hello",
      minutes: 0.75,
      lines: [
        { who: "Faisal", text: `Hi friends! I'm Faisal! Today we are learning: ${topic.title}!` },
        { who: friend, text: `Hello! I'm ${topic.friend}. Let's go on an adventure!` },
      ],
    },
    { part: "Story and learning", minutes: Number(storyMinutes.toFixed(2)), lines: teach },
    {
      part: "Repeat and practice",
      minutes: 0.75,
      lines: [{ who: "Faisal", text: `Let's say them all again! ${points.map(capital).join("! ")}!` }],
    },
    { part: "Topic song", minutes: 1, lines: songLines },
    { part: "Quiz", minutes: 1, lines: quiz.map((q) => ({ who: "Narrator", text: q.question })) },
    { part: "Lesson", minutes: 0.25, lines: [{ who: "Narrator", text: `Today we learned about ${topic.title.toLowerCase()}. Keep learning every day!` }] },
    { part: "Sing-along poem", minutes: 1, lines: SING_ALONG_POEM.map((text, index) => ({ who: index % 2 === 0 ? "Faisal" : "Bunny", text })) },
    {
      part: "Bye and subscribe",
      minutes: 0.25,
      lines: [
        { who: "Faisal", text: "Bye bye, friends! See you tomorrow!" },
        { who: "Narrator", text: `Subscribe for more fun with ${CHANNEL_NAME}!` },
      ],
    },
  ];
  const minutes = Number(parts.reduce((sum, part) => sum + part.minutes, 0).toFixed(2));
  return { topicNo: topic.no, title: topic.title, friend: topic.friend, minutes, parts, quiz, lesson: `Today we learned about ${topic.title.toLowerCase()}.` };
}

export type VideoMeta = { title: string; description: string; tags: string[]; hashtags: string[] };

/** What the video teaches, in the words the lesson uses (each letter, number or word), for the description. */
function taughtPoints(topic: StudioTopic) {
  const lesson = lessonFor(topic.no);
  const fromLesson = (lesson?.items || []).map((item) => item.sub || item.card).filter(Boolean);
  const points = fromLesson.length ? fromLesson : learnPoints(topic);
  return points.slice(0, 10);
}

function hashtag(text: string) {
  return `#${text.toLowerCase().replace(/[^a-z0-9]+/g, "")}`;
}

/**
 * YouTube limits: title 100 characters, tags 500 characters in total. The real chapters are added
 * by the Marketing Agent after upload, from the finished video's timeline.
 */
export function writeMeta(topic: StudioTopic, script: VideoScript = writeScript(topic)): VideoMeta {
  void script;
  const points = taughtPoints(topic);
  const lesson = lessonFor(topic.no);
  const islamic = /islam/i.test(topic.category);
  let title = `${topic.title} | ${CHANNEL_NAME} | Learning Cartoon for Kids`;
  if (title.length > 100) title = `${topic.title} | ${CHANNEL_NAME}`.slice(0, 100);

  const hashtags = ["#kidslearning", "#cartoonforkids", hashtag(topic.category), "#faisalandbunny"];
  const description = [
    `${topic.title} for kids! Join Faisal and ${topic.friend} in a fun learning cartoon with a song, a quiz and a sing-along poem.`,
    "",
    "In this video kids learn:",
    ...points.map((point) => `• ${capital(point)}`),
    ...(lesson?.moral ? ["", `Lesson of the day: ${lesson.moral}`] : []),
    "",
    "Sing along, answer the quiz and learn something new every day!",
    "",
    `Subscribe to ${CHANNEL_NAME} for a new learning video every day.`,
    "Made for kids. Characters, voices and music are made with computer tools.",
    "",
    hashtags.join(" "),
  ].join("\n");

  const raw = [
    topic.title,
    `${topic.title} for kids`,
    "kids learning",
    "cartoon for kids",
    "educational video for kids",
    "Faisal and Bunny",
    topic.category,
    `${topic.category} for kids`,
    ...(islamic ? ["islamic cartoon for kids", "muslim kids", "islamic kids videos"] : []),
    "preschool learning",
    "toddler learning",
    "kids songs",
    "learning songs",
    "nursery rhymes",
    ...learnPoints(topic),
    ...points,
  ];
  const tags: string[] = [];
  let length = 0;
  for (const item of raw) {
    const tag = item.replace(/[<>",]/g, "").trim().slice(0, 60);
    if (!tag || tags.some((t) => t.toLowerCase() === tag.toLowerCase())) continue;
    if (length + tag.length + 1 > 480) break;
    tags.push(tag);
    length += tag.length + 1;
  }
  return { title, description, tags, hashtags };
}

const PALETTE = ["#ff8a3d", "#2f9bff", "#22b35e", "#e8457c", "#8a5cf6", "#f2b705"];

function escapeXml(text: string) {
  return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

/** A 1280x720 thumbnail layout. The laptop places the character art and saves a PNG from it. */
export function thumbnailSvg(topic: StudioTopic) {
  const color = PALETTE[topic.no % PALETTE.length];
  const words = topic.title.split(" ");
  const lines: string[] = [];
  let line = "";
  for (const word of words) {
    if ((line + " " + word).trim().length > 16 && line) {
      lines.push(line);
      line = word;
    } else line = `${line} ${word}`.trim();
  }
  if (line) lines.push(line);
  const shown = lines.slice(0, 3);
  const size = shown.length > 2 ? 78 : 96;
  const text = shown
    .map((l, i) => `<text x="60" y="${210 + i * (size + 14)}" font-family="Arial Black, Arial" font-weight="900" font-size="${size}" fill="#fff" stroke="#1c1917" stroke-width="10" paint-order="stroke">${escapeXml(l)}</text>`)
    .join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
<rect width="1280" height="720" fill="${color}"/>
<circle cx="1050" cy="420" r="330" fill="#ffffff" opacity="0.25"/>
<rect x="40" y="40" rx="28" width="420" height="70" fill="#ffffff"/>
<text x="250" y="88" text-anchor="middle" font-family="Arial" font-weight="700" font-size="34" fill="${color}">${escapeXml(topic.category)}</text>
${text}
<text x="60" y="660" font-family="Arial" font-weight="700" font-size="40" fill="#fff">Faisal &amp; ${escapeXml(topic.friend.split(" ")[0])}</text>
<g id="characters" data-faisal="right" data-friend="${escapeXml(topic.friend)}"/>
</svg>`;
}
