import { deskJson, guardAction } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { startWhyToday, whyTodayView, withWhy } from "@/lib/why/engine";
import { whyEnv } from "@/lib/why/publish";

/** The city series button: starts today's Dunya Ki Sair video only, from the next city with a written script. */
export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const env = whyEnv(getStore());
  return withWhy((db) => {
    const result = startWhyToday(db, env);
    return deskJson({ ok: Boolean(result.run), duplicate: result.duplicate, message: result.message, why: whyTodayView(db) });
  });
}
