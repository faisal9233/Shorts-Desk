import { deskJson, guardAction } from "@/lib/shorts/access";
import { startToday } from "@/lib/studio/engine";
import { studioContext, withStudio } from "@/lib/studio/service";
import { todayView } from "@/lib/studio/view";

/** The kids channel button: starts today's Faisal and Bunny video only. The city series has its own button. */
export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const kids = withStudio((db) => {
    const { env } = studioContext(db);
    const result = startToday(db, env);
    return { ...result, today: todayView(db) };
  });
  return deskJson({
    ok: Boolean(kids.run),
    duplicate: kids.duplicate,
    message: `Faisal and Bunny: ${kids.message}`,
    today: kids.today,
  });
}
