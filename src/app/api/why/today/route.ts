import { deskJson, guardRead } from "@/lib/shorts/access";
import { whyTodayView, withWhy } from "@/lib/why/engine";

export async function GET(request: Request) {
  const access = await guardRead(request);
  if (access instanceof Response) return access;
  return deskJson({ why: withWhy((db) => whyTodayView(db)) });
}
