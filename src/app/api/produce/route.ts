import { z } from "zod";
import { deskJson, guardAction } from "@/lib/shorts/access";
import { dailyLimitMessage } from "@/lib/shorts/channels";
import { pythonEngine } from "@/lib/shorts/engine";
import { productionRequest } from "@/lib/shorts/production";
import { produceShort } from "@/lib/shorts/pipeline";
import { beginRender, finishRender } from "@/lib/shorts/runtime";
import { dashboardMode } from "@/lib/shorts/session";
import { queueRemoteJob } from "@/lib/shorts/worker-link";

const bodySchema = z.object({
  topic: z.string().min(1).max(180),
  channelId: z.string().min(1).max(80).optional(),
  sourceNotes: z.string().max(4000).optional(),
  angle: z.string().max(40).optional(),
});

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "Enter a topic for the Short." }, 400);
  const prepared = productionRequest(parsed.data);
  if (!prepared.ok) return deskJson(prepared, 400);
  const channelId = parsed.data.channelId || access.store.listChannels().find((channel) => channel.activation === "pilot")?.id;
  if (!channelId) return deskJson({ ok: false, message: "Add a pilot channel before generating a Short." }, 422);
  const requestInput = { channelId, topic: prepared.topic, sourceNotes: prepared.sourceNotes, angle: prepared.angle };
  if (dashboardMode()) {
    const channel = access.store.getChannel(channelId);
    if (!channel || channel.activation !== "pilot") return deskJson({ ok: false, message: "Only the pilot channel can generate a Short." }, 422);
    const used = access.store.generationUsed(channel.id);
    if (used >= channel.dailyTarget) {
      return deskJson(
        {
          ok: false,
          message: dailyLimitMessage({
            name: channel.name,
            kept: used,
            published: access.store.publishedToday(channel.id),
            target: channel.dailyTarget,
          }),
        },
        422,
      );
    }
    const queued = queueRemoteJob(access.store, requestInput);
    return deskJson(queued, queued.ok ? 200 : 422);
  }
  if (!beginRender()) return deskJson({ ok: false, message: "A render is already running on this machine." }, 429);
  try {
    const result = await produceShort(access.store, { ...requestInput, outDir: access.media }, pythonEngine());
    return deskJson(result, result.ok ? 200 : 422);
  } finally {
    finishRender();
  }
}
