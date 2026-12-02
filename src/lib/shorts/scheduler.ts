import type { ShortsStore } from "./db";
import type { MediaEngine } from "./pipeline";
import { produceShort } from "./pipeline";

export async function runDueJobs(store: ShortsStore, engine: MediaEngine, outDir: string, now = new Date()) {
  const pilot = store.listChannels().find((channel) => channel.activation === "pilot");
  if (!pilot) return { ran: false as const, message: "No pilot channel is active." };
  const topic = store.nextTopic(pilot.id);
  if (!topic) return { ran: false as const, message: "No topic is waiting. The scheduler did not invent one." };
  const result = await produceShort(
    store,
    { channelId: pilot.id, topic: topic.topic, sourceNotes: topic.sourceNotes, angle: topic.angle, outDir },
    engine,
    now,
  );
  if (/today's target|already used/i.test(result.message)) return { ran: false as const, message: result.message };
  store.finishTopic(topic.id, result.ok ? "done" : "failed");
  return { ran: true as const, ...result };
}
