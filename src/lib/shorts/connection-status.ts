export type YoutubeLabel = "Connected" | "Reauthorization required" | "Not connected yet";
export type WorkerLabel = "Running" | "Reconnecting" | "Offline";

const RUNNING_MS = 2 * 60 * 1000;
const RECONNECTING_MS = 10 * 60 * 1000;
export const LOW_DISK_BYTES = 2 * 1024 * 1024 * 1024;

export function youtubeConnectionLabel(input: { hasToken: boolean; connectionStatus: string | null }) {
  if (input.connectionStatus === "needs_setup") {
    return {
      label: "Reauthorization required" as const,
      detail: "Google revoked the saved authorization. Connect the channel once again. Shutting down the laptop does not do this.",
    };
  }
  if (input.hasToken) {
    const quota = input.connectionStatus === "quota_paused" ? " Uploads are paused because YouTube's quota is used up." : "";
    return {
      label: "Connected" as const,
      detail: `The refresh token is saved.${quota} The laptop being offline does not disconnect YouTube.`,
    };
  }
  return {
    label: "Not connected yet" as const,
    detail: "Connect YouTube once from Channels. A later restart does not ask again unless Google revokes the authorization.",
  };
}

export function workerPresence(lastSeen: string | null, now = Date.now()): { label: WorkerLabel; detail: string } {
  if (!lastSeen) return { label: "Offline", detail: "No laptop worker has checked in. The YouTube connection is unchanged." };
  const age = now - new Date(lastSeen).getTime();
  if (!Number.isFinite(age) || age < 0) return { label: "Offline", detail: "The last check-in could not be read. The YouTube connection is unchanged." };
  if (age <= RUNNING_MS) return { label: "Running", detail: "The laptop worker checked in within the last two minutes." };
  if (age <= RECONNECTING_MS) return { label: "Reconnecting", detail: "The laptop missed a recent check-in. Its registration and the YouTube connection are unchanged." };
  return { label: "Offline", detail: "The laptop worker is not checking in. The YouTube connection stays saved." };
}

export function storageWarning(freeBytes: number | null) {
  if (freeBytes == null || !Number.isFinite(freeBytes)) return "";
  if (freeBytes >= LOW_DISK_BYTES) return "";
  const gb = (freeBytes / 1024 ** 3).toFixed(1);
  return `The laptop has ${gb} GB free. The Daily Video Target was not changed. Rendering stops with an error if the disk fills, instead of quietly making fewer videos.`;
}

export function youtubeRevoked(message: string) {
  return /invalid_grant/i.test(message);
}
