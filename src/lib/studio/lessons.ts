import lessons from "./lessons.json";

/**
 * Written lessons: the real teaching content for each topic (every letter A to Z, every number, a story and its moral).
 * The laptop builds the video from the lesson, so a topic without one is not made: a video that only repeats
 * the topic's title is worse than no video.
 */
export type LessonLine = { who: string; text: string; card?: string; sub?: string };
export type LessonItem = { card: string; sub?: string; pic?: string; lines: LessonLine[]; repeat: string; answer?: string };
export type Lesson = {
  intro?: LessonLine[];
  story?: LessonLine[];
  items: LessonItem[];
  moral?: string;
  moral_card?: string;
  review_question?: string;
  song: string[];
  quiz: Array<{ question: string; choices: string[]; answer: string }>;
  recap?: string;
};

const LESSONS = lessons as unknown as Record<string, Lesson>;

export function lessonFor(topicNo: number): Lesson | null {
  return LESSONS[String(topicNo)] || null;
}

export function lessonCount() {
  return Object.keys(LESSONS).length;
}
