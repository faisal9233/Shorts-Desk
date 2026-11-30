import { readFileSync } from "fs";
import { join } from "path";
import { buildInstallerCmd } from "@/lib/shorts/installer";

export async function GET(request: Request) {
  const script = readFileSync(join(process.cwd(), "scripts", "install-laptop.ps1"), "utf8");
  const body = buildInstallerCmd(new URL(request.url).origin, script);
  if (!body) {
    return new Response("The installer is only available from the Shorts Desk dashboard.", {
      status: 400,
      headers: { "cache-control": "no-store" },
    });
  }
  return new Response(body, {
    headers: {
      "content-type": "application/octet-stream",
      "content-disposition": 'attachment; filename="Install-Shorts-Desk.cmd"',
      "cache-control": "no-store",
    },
  });
}
