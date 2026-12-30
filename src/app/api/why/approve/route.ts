import { z } from "zod";
import { deskJson, guardAction } from "@/lib/shorts/access";
import { approveRun, whyTodayView, withWhy } from "@/lib/why/engine";

const Body = z.object({ runId: z.string().min(1).max(80) });

/** The owner watched the finished Dunya Ki Sair video and approves the upload. */
export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const parsed = Body.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "Name the video." }, 400);
  return withWhy((db) => {
    const result = approveRun(db, parsed.data.runId);
    return deskJson({ ...result, why: whyTodayView(db) }, result.ok ? 200 : 409);
  });
}
