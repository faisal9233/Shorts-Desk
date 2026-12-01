import { readFileSync } from "fs";
import { describe, expect, it } from "vitest";
import { buildInstallerCmd, buildInstallerScript, INSTALLER_VERSION, newestApprovedCommit } from "../src/lib/shorts/installer";

const script = buildInstallerScript(readFileSync("scripts/install-laptop.ps1", "utf8"), readFileSync("scripts/register-worker-task.ps1", "utf8"));

describe("one-click laptop installer", () => {
  it("downloads only an approved Shorts Desk commit and keeps local files", () => {
    const cmd = buildInstallerCmd("https://shorts-desk.onrender.com", script);
    expect(cmd).toContain('set "DASHBOARD=https://shorts-desk.onrender.com"');
    expect(cmd).toContain("### SHORTS-DESK-INSTALL");
    expect(cmd).toContain("https://github.com/faisal9233/Shorts-Desk.git");
    expect(cmd).toContain("The existing .env file was left unchanged.");
    expect(cmd).toContain("ls-tree -r --name-only");
    expect(cmd).toContain("src/lib/shorts/self-update.ts");
    expect(cmd).toContain("NexaPilot");
    expect(cmd).not.toContain("git clean");
    expect(cmd).not.toContain("gh auth");
    expect(cmd).not.toContain("credential fill");
    expect(cmd).toContain("Tls12");
    expect(cmd).toContain("credential.helper");
    expect(cmd).toContain("if (-not $?) { exit 1 }");
    expect(script.startsWith("param(")).toBe(true);
    expect(cmd).toContain("Register-DeskTask");
    expect(cmd).not.toContain("install-worker-startup.ps1");
    expect(cmd).toContain(`Shorts Desk installer ${INSTALLER_VERSION}`);
    expect(cmd).toContain("Windows error code:");
    expect(cmd).toContain("The startup task ShortsDeskWorker was not registered");
    expect(readFileSync("src/app/api/worker/installer/route.ts", "utf8")).toContain("Install-Shorts-Desk-${INSTALLER_VERSION}.cmd");
    expect(cmd).not.toContain("Write-Host $token");
    expect(cmd).not.toContain("Write-Host $secret");
    expect(buildInstallerCmd("http://evil.example", script)).toBeNull();
    expect(buildInstallerCmd("https://user:token@shorts-desk.onrender.com", script)).toBeNull();
    expect(buildInstallerCmd("http://127.0.0.1:4721", script)).toContain("http://127.0.0.1:4721");
    expect(newestApprovedCommit(["failure", "pending", "success", "success"])).toBe(2);
    expect(newestApprovedCommit(["failure", "pending"])).toBeNull();
  });
});
