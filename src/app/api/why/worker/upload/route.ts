import { z } from "zod";
import { googleClientId, googleClientSecret } from "@/lib/app-keys";
import { deskJson } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { workerAuthorized } from "@/lib/shorts/worker-link";
import { openWhyDb } from "@/lib/why/engine";
import { whyUploadInstruction } from "@/lib/why/publish";

const Body = z.object({ runId: z.string().min(1).max(80), platform: z.enum(["youtube", "facebook"]) });

/** The laptop asks before each Dunya Ki Sair upload. The token it gets is used once and never stored on the laptop. */
export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) return deskJson({ upload: false, message: "The worker token was not accepted." }, 401);
  const parsed = Body.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ upload: false, message: "Name the video and the platform." }, 400);
  const db = openWhyDb();
  try {
    return deskJson(await whyUploadInstruction(db, getStore(), parsed.data, { clientId: googleClientId(), clientSecret: googleClientSecret() }));
  } finally {
    db.close();
  }
}
