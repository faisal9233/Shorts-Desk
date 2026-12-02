import { readFileSync } from "fs";
import { join } from "path";
import { buildInstallerCmd, buildInstallerScript, INSTALLER_VERSION } from "@/lib/shorts/installer";
import { deskOriginFromRequest } from "@/lib/shorts/public-origin";

export async function GET(request: Request) {
  const task = readFileSync(join(process.cwd(), "scripts", "register-worker-task.ps1"), "utf8");
  const install = readFileSync(join(process.cwd(), "scripts", "install-laptop.ps1"), "utf8");
  const script = buildInstallerScript(install, task);
  const origin = deskOriginFromRequest(request);
  const body = origin ? buildInstallerCmd(origin, script) : null;
  if (!body) {
    return new Response("The installer is only available from the Shorts Desk dashboard.", {
      status: 400,
      headers: { "cache-control": "no-store" },
    });
  }
  return new Response(body, {
    headers: {
      "content-type": "application/octet-stream",
      "content-disposition": `attachment; filename="Install-Shorts-Desk-${INSTALLER_VERSION}.cmd"`,
      "cache-control": "no-store",
    },
  });
}
