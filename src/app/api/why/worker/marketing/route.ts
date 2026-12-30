import { z } from "zod";
import { googleClientId, googleClientSecret } from "@/lib/app-keys";
import { deskJson } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { workerAuthorized } from "@/lib/shorts/worker-link";
import { openWhyDb } from "@/lib/why/engine";
import { whyMarketingInstruction } from "@/lib/why/publish";

const Body = z.object({
  runId: z.string().min(1).max(80),
  chapters: z.array(z.object({ at: z.number().nonnegative().max(36_000), name: z.string().min(1).max(80) })).max(40).default([]),
  short: z.boolean().default(false),
});

/** After the YouTube upload the laptop asks what Dunya Ki Sair's Marketing Agent may do. */
export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) return deskJson({ marketing: false, message: "The worker token was not accepted." }, 401);
  const parsed = Body.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ marketing: false, message: "Name the video." }, 400);
  const db = openWhyDb();
  try {
    return deskJson(await whyMarketingInstruction(db, getStore(), parsed.data, { clientId: googleClientId(), clientSecret: googleClientSecret() }));
  } finally {
    db.close();
  }
}
