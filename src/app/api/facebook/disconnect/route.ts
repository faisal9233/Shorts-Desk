import { deskJson, guardAction } from "@/lib/shorts/access";
import { disconnectFacebook } from "@/lib/studio/facebook";

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  disconnectFacebook(access.store);
  return deskJson({ ok: true, message: "Facebook is disconnected. Nothing will be posted there." });
}
