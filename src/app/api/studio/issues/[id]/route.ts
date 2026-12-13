import { deskJson, guardAction } from "@/lib/shorts/access";
import { resolveIssue } from "@/lib/studio/engine";
import { withStudio } from "@/lib/studio/service";

export async function POST(request: Request, { params }: { params: Promise<{ id: string }> }) {
  const access = await guardAction(request);
  if (access instanceof Response) return access;
  const id = Number((await params).id);
  if (!Number.isInteger(id) || id < 1) return deskJson({ ok: false, message: "Unknown issue." }, 400);
  const changed = withStudio((db) => resolveIssue(db, id));
  return deskJson({ ok: changed, message: changed ? "Marked as fixed." : "That issue was already closed." });
}
