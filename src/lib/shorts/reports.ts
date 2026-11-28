import type { AgentName, AgentTask, VideoRecord } from "./types";
import { AGENTS } from "./types";
import { periodStart } from "./time";

export type AgentRollup = {
  agent: AgentName;
  tasks: number;
  succeeded: number;
  failed: number;
  generated: number;
  checked: number;
  uploaded: number;
};

export function buildReport(input: { tasks: AgentTask[]; videos: VideoRecord[]; range: "day" | "week" | "month"; now: Date }) {
  const start = periodStart(input.range, input.now).getTime();
  const tasks = input.tasks.filter((task) => new Date(task.startedAt).getTime() >= start);
  const videos = input.videos.filter((video) => new Date(video.createdAt).getTime() >= start);
  const rollups: AgentRollup[] = AGENTS.map((agent) => {
    const mine = tasks.filter((task) => task.agent === agent);
    return {
      agent,
      tasks: mine.length,
      succeeded: mine.filter((task) => task.success).length,
      failed: mine.filter((task) => !task.success).length,
      generated: agent === "editor" ? mine.filter((task) => task.success).length : 0,
      checked: agent === "quality" ? mine.length : 0,
      uploaded: agent === "publishing" ? mine.filter((task) => task.success && task.task === "Upload to YouTube").length : 0,
    };
  });
  return {
    range: input.range,
    start: new Date(start).toISOString(),
    tasks,
    generated: videos.length,
    checked: tasks.filter((task) => task.agent === "quality").length,
    failedVideos: videos.filter((video) => video.status === "failed").length,
    uploaded: videos.filter((video) => video.status === "published").length,
    rollups,
  };
}
