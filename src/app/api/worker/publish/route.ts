import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { workerAuthorized } from "@/lib/shorts/worker-link";
import { workerUploadInstruction } from "@/lib/shorts/worker-publish";
import { googleClientId, googleClientSecret } from "@/lib/app-keys";

const bodySchema = z.object({ videoId: z.string().min(8).max(80) });

export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ upload: false, message: "The worker token was not accepted." }, 401);
  }
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ upload: false, message: "The worker did not name a Short." }, 400);
  const instruction = await workerUploadInstruction(getStore(), parsed.data.videoId, {
    clientId: googleClientId(),
    clientSecret: googleClientSecret(),
  });
  return deskJson(instruction);
}
