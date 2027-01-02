import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { workerAuthorized } from "@/lib/shorts/worker-link";
import { applyWhyUpdate, withWhy } from "@/lib/why/engine";
import { whyEnv } from "@/lib/why/publish";

const Update = z.object({
  runId: z.string().min(1).max(80),
  agent: z.enum(["voice", "animation", "quality", "youtube", "facebook", "marketing"]),
  status: z.enum(["waiting", "active", "done", "blocked", "failed"]),
  message: z.string().max(2000).optional(),
  video: z.object({ file: z.string().max(400).optional(), seconds: z.number().nonnegative().optional() }).optional(),
  url: z.string().url().max(400).optional(),
  playlistUrl: z.string().url().max(400).optional(),
  credits: z.array(z.string().min(1).max(300)).max(60).optional(),
});

/** The laptop reports each agent's progress on Dunya Ki Sair's video. */
export async function POST(request: Request) {
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  const parsed = Update.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "The report was not in the expected shape." }, 400);
  const env = whyEnv(getStore());
  const result = withWhy((db) => applyWhyUpdate(db, env, parsed.data));
  return deskJson(result, result.ok ? 200 : 404);
}
