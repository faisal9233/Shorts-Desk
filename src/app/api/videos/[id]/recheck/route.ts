import { deskJson, guardAction } from "@/lib/shorts/access";
import { recheckShort } from "@/lib/shorts/recheck";

export async function POST(request: Request, context: { params: Promise<{ id: string }> }) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const { id } = await context.params;
  const result = await recheckShort(access.store, id);
  return deskJson(result, result.ok ? 200 : 422);
}
