import { z } from "zod";
import { deskJson } from "@/lib/shorts/access";
import { saveHostCheck } from "@/lib/shorts/kids/service";
import { workerAuthorized } from "@/lib/shorts/worker-link";

const checkSchema = z.object({
  name: z.string().max(40),
  status: z.enum(["pass", "fail", "not_tested"]),
  detail: z.string().max(400),
});

const bodySchema = z.object({
  testedOnWindows: z.boolean(),
  readyToRender: z.boolean(),
  checks: z.array(checkSchema).max(20),
  workerCommit: z.string().regex(/^[0-9a-f]{7,40}$/i).optional(),
  updateMessage: z.string().max(500).optional(),
});

export async function POST(request: Request) {
  const site = request.headers.get("sec-fetch-site");
  if (site && site !== "same-origin" && site !== "none") {
    return deskJson({ ok: false, message: "The tool check was refused." }, 403);
  }
  if (!workerAuthorized(request.headers.get("authorization"), process.env.WORKER_TOKEN)) {
    return deskJson({ ok: false, message: "The worker token was not accepted." }, 401);
  }
  const parsed = bodySchema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return deskJson({ ok: false, message: "The tool check was not accepted." }, 400);
  saveHostCheck({
    testedOnWindows: parsed.data.testedOnWindows,
    readyToRender: parsed.data.readyToRender && parsed.data.testedOnWindows,
    workerCommit: parsed.data.workerCommit || "",
    updateMessage: parsed.data.updateMessage || "",
    checks: parsed.data.checks,
  });
  return deskJson({
    ok: true,
    message: parsed.data.testedOnWindows ? "The Windows tool check was saved. Nothing was uploaded." : "The tool check was saved. It did not run on Windows.",
    upload: false,
  });
}
