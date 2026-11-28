import { deskJson, guardAction } from "@/lib/shorts/access";
import { advancePublishing } from "@/lib/shorts/pipeline";
import { uploadYoutubeShort } from "@/lib/shorts/youtube";

export async function POST(request: Request, context: { params: Promise<{ id: string }> }) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const { id } = await context.params;
  const result = await advancePublishing(access.store, id, uploadYoutubeShort);
  return deskJson(result, result.ok ? 200 : 422);
}
