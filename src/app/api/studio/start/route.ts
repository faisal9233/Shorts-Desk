import { deskJson, guardAction } from "@/lib/shorts/access";
import { startToday } from "@/lib/studio/engine";
import { studioContext, withStudio } from "@/lib/studio/service";
import { todayView } from "@/lib/studio/view";

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  return withStudio((db) => {
    const { env } = studioContext(db);
    const result = startToday(db, env);
    return deskJson({ ok: Boolean(result.run), duplicate: result.duplicate, message: result.message, today: todayView(db) });
  });
}
