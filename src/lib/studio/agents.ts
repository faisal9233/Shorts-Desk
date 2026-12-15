export type AgentId =
  | "head"
  | "topic"
  | "script"
  | "seo"
  | "thumbnail"
  | "voice"
  | "animation"
  | "quality"
  | "youtube"
  | "facebook"
  | "marketing";

export type StepStatus = "waiting" | "active" | "done" | "blocked" | "failed";

/** Where the work happens: here on the desk, on the Windows laptop, or on a social platform. */
export type AgentPlace = "desk" | "laptop" | "platform";

export type AgentSpec = {
  id: AgentId;
  name: string;
  role: string;
  place: AgentPlace;
  /** Planned minutes of work, used for the progress bar and the time estimate. */
  minutes: number;
};

export const AGENTS: readonly AgentSpec[] = [
  { id: "head", name: "Head Agent", role: "Gives every agent its task, checks their work and writes the daily report.", place: "desk", minutes: 1 },
  { id: "topic", name: "Topic Agent", role: "Picks the next topic from the 1000-topic list, one by one.", place: "desk", minutes: 1 },
  { id: "script", name: "Script Agent", role: "Writes the 8-minute script: story, song, quiz, lesson and the sing-along poem.", place: "desk", minutes: 2 },
  { id: "seo", name: "Title & Tags Agent", role: "Writes the title, description, tags and hashtags.", place: "desk", minutes: 1 },
  { id: "thumbnail", name: "Thumbnail Agent", role: "Designs the thumbnail with the topic and the characters.", place: "desk", minutes: 2 },
  { id: "voice", name: "Voice Agent", role: "Records every line in the characters' voices and sings the songs.", place: "laptop", minutes: 10 },
  { id: "animation", name: "Animation Agent", role: "Animates Faisal and the friends and renders the 1920x1080 video.", place: "laptop", minutes: 60 },
  { id: "quality", name: "Quality Agent", role: "Checks length (8+ minutes), sound level, captions and the picture.", place: "laptop", minutes: 3 },
  { id: "youtube", name: "YouTube Agent", role: "Uploads the video to YouTube as Made for Kids with the title, tags and thumbnail.", place: "platform", minutes: 5 },
  { id: "facebook", name: "Facebook Agent", role: "Publishes the video on the Facebook page with the YouTube link.", place: "platform", minutes: 5 },
  {
    id: "marketing",
    name: "Marketing Agent",
    role: "Adds the video to its category playlist, makes and uploads a sing-along Short, and writes the real chapters into the description.",
    place: "platform",
    minutes: 5,
  },
];

export const AGENT_BY_ID = new Map(AGENTS.map((agent) => [agent.id, agent]));

export const TOTAL_MINUTES = AGENTS.reduce((sum, agent) => sum + agent.minutes, 0);

export const STATUS_LABEL: Record<StepStatus | "idle", string> = {
  idle: "Idle",
  waiting: "Waiting",
  active: "Working",
  done: "Done",
  blocked: "Blocked",
  failed: "Failed",
};
