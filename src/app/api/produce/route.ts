import { z } from "zod";
import { deskJson, guardAction } from "@/lib/shorts/access";
import { pythonEngine } from "@/lib/shorts/engine";
import { produceShort } from "@/lib/shorts/pipeline";
import { beginRender, finishRender } from "@/lib/shorts/runtime";
import { dashboardMode } from "@/lib/shorts/session";
import { ANGLES, type Angle } from "@/lib/shorts/types";
import { queueRemoteJob } from "@/lib/shorts/worker-link";

const bodySchema = z.object({
  channelId: z.string().min(1).max(80),
  topic: z.string().min(1).max(180),
  sourceNotes: z.string().min(1).max(4000),
  angle: z.string().max(40).optional(),
});

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "Topic, note, and channel are required." }, 400);
  const angle = ANGLES.find((item) => item === parsed.data.angle) as Angle | undefined;
  if (dashboardMode()) {
    const queued = queueRemoteJob(access.store, { ...parsed.data, angle });
    return deskJson(queued, queued.ok ? 200 : 422);
  }
  if (!beginRender()) return deskJson({ ok: false, message: "A render is already running on this machine." }, 429);
  try {
    const result = await produceShort(
      access.store,
      { ...parsed.data, angle, outDir: access.media },
      pythonEngine(),
    );
    return deskJson(result, result.ok ? 200 : 422);
  } finally {
    finishRender();
  }
}
