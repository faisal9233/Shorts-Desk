import list from "./topics.json";

export type StudioTopic = {
  no: number;
  day: number;
  category: string;
  title: string;
  learn: string;
  friend: string;
};

/** The 1000-topic plan, in the order the videos are made (one a day). */
export const TOPICS: readonly StudioTopic[] = list as StudioTopic[];

export function topicByNo(no: number) {
  return TOPICS[no - 1]?.no === no ? TOPICS[no - 1] : TOPICS.find((topic) => topic.no === no);
}

/** The points a video has to teach, split from the "learn" column. */
export function learnPoints(topic: StudioTopic) {
  return topic.learn
    .split(/,\s*/)
    .map((part) => part.trim())
    .filter(Boolean);
}
