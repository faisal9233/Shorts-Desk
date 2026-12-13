import { z } from "zod";
import { deskJson, guardAction } from "@/lib/shorts/access";
import { selectFacebookPage } from "@/lib/studio/facebook";

const Body = z.object({ pageId: z.string().min(1).max(40) });

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const parsed = Body.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "Choose a Page." }, 400);
  const result = selectFacebookPage(access.store, parsed.data.pageId);
  return deskJson(result, result.ok ? 200 : 400);
}
