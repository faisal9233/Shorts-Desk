import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { workerAuthorized } from "@/lib/shorts/worker-link";
import { openStudioDb } from "@/lib/studio/db";
import { studioUploadInstruction } from "@/lib/studio/publish";
import { studioContext } from "@/lib/studio/service";
import { googleClientId, googleClientSecret } from "@/lib/app-keys";

const Body = z.object({ runId: z.string().min(1).max(80), platform: z.enum(["youtube", "facebook"]) });

/** The laptop asks before each upload. The token it gets is used once and never stored on the laptop. */
export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ upload: false, message: "The worker token was not accepted." }, 401);
  }
  const parsed = Body.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ upload: false, message: "Name the video and the platform." }, 400);
  const db = openStudioDb();
  try {
    const { env } = studioContext(db);
    const instruction = await studioUploadInstruction(db, getStore(), parsed.data, {
      ...env,
      clientId: googleClientId(),
      clientSecret: googleClientSecret(),
    });
    return deskJson(instruction);
  } finally {
    db.close();
  }
}
