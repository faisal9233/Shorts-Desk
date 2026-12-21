import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { workerAuthorized } from "@/lib/shorts/worker-link";
import { openStudioDb } from "@/lib/studio/db";
import { studioMarketingInstruction } from "@/lib/studio/publish";
import { studioContext } from "@/lib/studio/service";
import { googleClientId, googleClientSecret } from "@/lib/app-keys";

const Body = z.object({
  runId: z.string().min(1).max(80),
  chapters: z.array(z.object({ at: z.number().nonnegative().max(36_000), name: z.string().min(1).max(80) })).max(40).default([]),
  short: z.boolean().default(false),
});

/** After the YouTube upload the laptop asks what the Marketing Agent may do. The token is used once and never stored. */
export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ marketing: false, message: "The worker token was not accepted." }, 401);
  }
  const parsed = Body.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ marketing: false, message: "Name the video." }, 400);
  const db = openStudioDb();
  try {
    const { env } = studioContext(db);
    const instruction = await studioMarketingInstruction(db, getStore(), parsed.data, {
      ...env,
      clientId: googleClientId(),
      clientSecret: googleClientSecret(),
    });
    return deskJson(instruction);
  } finally {
    db.close();
  }
}
