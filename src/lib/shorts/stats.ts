import type { Channel, QueueItem, VideoRecord } from "./types";
import { periodStart } from "./time";

export type DashboardStats = {
  connectedChannels: number;
  totalChannels: number;
  videosGenerated: number;
  videosUploaded: number;
  uploadedToday: number;
  uploadedThisWeek: number;
  uploadedThisMonth: number;
  waitingQuality: number;
  waitingPublishing: number;
  failed: number;
  totalViews: number | null;
  viewsLabel: string;
  totalSubscribers: number | null;
  subscribersLabel: string;
  revenueLabel: string;
  estimatedRevenue: number | null;
  activeChannels: number;
  dailyUploadTarget: number;
};

export function summarize(input: { channels: Channel[]; videos: VideoRecord[]; queue: QueueItem[]; now: Date }): DashboardStats {
  const uploaded = input.videos.filter((video) => video.status === "published" && video.uploadedAt);
  const day = periodStart("day", input.now).getTime();
  const week = periodStart("week", input.now).getTime();
  const month = periodStart("month", input.now).getTime();
  const viewsKnown = input.channels.filter((channel) => channel.viewsSource === "youtube_api" && channel.totalViews != null);
  const subsKnown = input.channels.filter((channel) => channel.subscriberCount != null && channel.connectionStatus === "connected");
  const revenueKnown = input.channels.filter((channel) => channel.revenueSource === "youtube_api" && channel.revenueMicros != null);
  return {
    connectedChannels: input.channels.filter((channel) => channel.connectionStatus === "connected").length,
    totalChannels: input.channels.length,
    videosGenerated: input.videos.length,
    videosUploaded: uploaded.length,
    uploadedToday: uploaded.filter((video) => new Date(video.uploadedAt || 0).getTime() >= day).length,
    uploadedThisWeek: uploaded.filter((video) => new Date(video.uploadedAt || 0).getTime() >= week).length,
    uploadedThisMonth: uploaded.filter((video) => new Date(video.uploadedAt || 0).getTime() >= month).length,
    waitingQuality: input.videos.filter((video) => video.status === "quality_check").length,
    waitingPublishing: input.queue.filter((item) => item.state === "waiting_publish").length,
    failed: input.videos.filter((video) => video.status === "failed").length,
    totalViews: viewsKnown.length ? viewsKnown.reduce((sum, channel) => sum + (channel.totalViews || 0), 0) : null,
    viewsLabel: viewsKnown.length ? "Synced from YouTube Analytics." : "YouTube Analytics has not been synced.",
    totalSubscribers: subsKnown.length ? subsKnown.reduce((sum, channel) => sum + (channel.subscriberCount || 0), 0) : null,
    subscribersLabel: subsKnown.length ? "From connected channels only." : "Subscriber counts appear after YouTube is connected.",
    estimatedRevenue: revenueKnown.length ? revenueKnown.reduce((sum, channel) => sum + (channel.revenueMicros || 0), 0) / 1_000_000 : null,
    revenueLabel: revenueKnown.length
      ? "Sum of official YouTube revenue figures already stored."
      : "Estimated revenue is hidden until the official YouTube API provides it.",
    activeChannels: input.channels.filter((channel) => channel.activation === "pilot").length,
    dailyUploadTarget: input.channels
      .filter((channel) => channel.activation === "pilot")
      .reduce((sum, channel) => sum + channel.dailyTarget, 0),
  };
}
