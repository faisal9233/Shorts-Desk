import { deskJson, guardRead } from "@/lib/shorts/access";
import { loadProduction } from "@/lib/shorts/production";

export async function GET(request: Request, context: { params: Promise<{ id: string }> }) {
  const access = await guardRead(request);
  if (access instanceof Response) return access;
  const { id } = await context.params;
  const view = loadProduction(access.store, id);
  if (!view) return deskJson({ ok: false, message: "That Short could not be found." }, 404);
  return deskJson({ ok: true, ...view });
}
