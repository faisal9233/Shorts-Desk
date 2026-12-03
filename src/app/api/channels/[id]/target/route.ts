import { deskJson, guardAction } from "@/lib/shorts/access";

export async function POST(request: Request, context: { params: Promise<{ id: string }> }) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const { id } = await context.params;
  if (!access.store.getChannel(id)) return deskJson({ ok: false, message: "Channel not found." }, 404);
  return deskJson({
    ok: true,
    message: "There is no daily video limit. Create Video can queue another Short at any time. Nothing was uploaded.",
  });
}
