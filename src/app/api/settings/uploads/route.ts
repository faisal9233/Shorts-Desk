import { z } from "zod";
import { deskJson, guardAction } from "@/lib/shorts/access";
import { setArm } from "@/lib/studio/arm-backup";

const bodySchema = z.object({ confirm: z.string().max(40) });

export async function POST(request: Request) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "Confirmation text is required." }, 400);
  const store = access.store;
  if (parsed.data.confirm === "ARM UPLOADS") {
    setArm(store, true);
    return deskJson({ ok: true, message: "Uploads are armed. A video still needs OAuth, a passing check, and quota." });
  }
  if (parsed.data.confirm === "LOCK UPLOADS") {
    setArm(store, false);
    return deskJson({ ok: true, message: "Uploads are locked again." });
  }
  return deskJson({ ok: false, message: "Type ARM UPLOADS or LOCK UPLOADS exactly." }, 422);
}
