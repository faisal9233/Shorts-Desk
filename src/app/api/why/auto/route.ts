import { z } from "zod";
import { deskJson, guardAction } from "@/lib/shorts/access";
import { setAutoPublish, whyTodayView, withWhy } from "@/lib/why/engine";

const Body = z.object({ on: z.boolean() });

/** Turns Dunya Ki Sair's automatic publishing on (only after one approved video) or off. */
export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const parsed = Body.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "Say on or off." }, 400);
  return withWhy((db) => {
    const result = setAutoPublish(db, parsed.data.on);
    return deskJson({ ...result, why: whyTodayView(db) }, result.ok ? 200 : 409);
  });
}
