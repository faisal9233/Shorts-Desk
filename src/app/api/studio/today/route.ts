import { deskJson, guardRead } from "@/lib/shorts/access";
import { counts } from "@/lib/studio/engine";
import { studioContext, withStudio } from "@/lib/studio/service";
import { todayView } from "@/lib/studio/view";

export async function GET(request: Request) {
  const access = await guardRead(request);
  if (access instanceof Response) return access;
  return withStudio((db) => {
    studioContext(db);
    return deskJson({ ok: true, today: todayView(db), counts: counts(db) });
  });
}
