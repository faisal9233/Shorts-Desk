import { deskJson, guardAction } from "@/lib/shorts/access";
import { getStore } from "@/lib/shorts/runtime";
import { startToday } from "@/lib/studio/engine";
import { studioContext, withStudio } from "@/lib/studio/service";
import { todayView } from "@/lib/studio/view";
import { startWhyToday, whyTodayView, withWhy } from "@/lib/why/engine";
import { whyEnv } from "@/lib/why/publish";

/** One button starts today's work on both channels: Faisal and Bunny (kids) and Everyday Why. Each keeps its own runs. */
export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const kids = withStudio((db) => {
    const { env } = studioContext(db);
    const result = startToday(db, env);
    return { ...result, today: todayView(db) };
  });
  const env = whyEnv(getStore());
  const why = withWhy((db) => {
    const result = startWhyToday(db, env);
    return { ...result, view: whyTodayView(db) };
  });
  return deskJson({
    ok: Boolean(kids.run) || Boolean(why.run),
    duplicate: kids.duplicate && why.duplicate,
    message: [`Faisal and Bunny: ${kids.message}`, why.message].join(" "),
    today: kids.today,
    why: why.view,
  });
}
