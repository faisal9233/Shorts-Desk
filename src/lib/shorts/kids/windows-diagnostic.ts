import { spawnSync } from "child_process";
import { join } from "path";

export type KidsCheckStatus = "pass" | "fail" | "not_tested";

export type KidsCheck = {
  name: string;
  status: KidsCheckStatus;
  detail: string;
};

export type KidsDiagnostic = {
  testedOnWindows: boolean;
  readyToRender: boolean;
  checks: KidsCheck[];
};

const CHECK_NAMES = [
  "blender",
  "ffmpeg",
  "ffprobe",
  "python",
  "dependencies",
  "piper",
  "storage",
  "write",
  "worker",
  "powershell",
  "renderDirectory",
] as const;

const NOT_TESTED = "This check runs on the Windows laptop. It was not run here.";

export function untouchedWindowsDiagnostic(): KidsDiagnostic {
  return {
    testedOnWindows: false,
    readyToRender: false,
    checks: CHECK_NAMES.map((name) => ({ name, status: "not_tested" as const, detail: NOT_TESTED })),
  };
}

export function diagnoseKidsHost(input?: {
  platform?: NodeJS.Platform;
  root?: string;
  runWindows?: (root: string) => { ok: boolean; stdout: string };
}): KidsDiagnostic {
  const platform = input?.platform || process.platform;
  if (platform !== "win32") return untouchedWindowsDiagnostic();
  const root = input?.root || process.cwd();
  const run = input?.runWindows || ((folder: string) => runPowerShellDiagnostic(folder));
  const result = run(root);
  if (!result.ok) {
    return {
      testedOnWindows: true,
      readyToRender: false,
      checks: CHECK_NAMES.map((name) => ({
        name,
        status: name === "powershell" ? ("fail" as const) : ("not_tested" as const),
        detail: name === "powershell"
          ? "powershell.exe did not return a Windows report. The other checks did not run."
          : "This check did not run because PowerShell did not return a report.",
      })),
    };
  }
  return parseWindowsDiagnostic(result.stdout);
}

export function parseWindowsDiagnostic(stdout: string): KidsDiagnostic {
  const start = stdout.indexOf("{");
  const end = stdout.lastIndexOf("}");
  if (start < 0 || end <= start) return failedParse();
  let body: { testedOnWindows?: unknown; readyToRender?: unknown; checks?: unknown };
  try {
    body = JSON.parse(stdout.slice(start, end + 1)) as typeof body;
  } catch {
    return failedParse();
  }
  if (body.testedOnWindows !== true) return untouchedWindowsDiagnostic();
  const checks = Array.isArray(body.checks) ? body.checks.flatMap(readCheck) : [];
  const byName = new Map(checks.map((check) => [check.name, check]));
  const full = CHECK_NAMES.map((name) => byName.get(name) || { name, status: "not_tested" as const, detail: "The Windows report omitted this check." });
  const required = ["blender", "ffmpeg", "ffprobe", "python", "dependencies", "piper", "storage", "write", "powershell", "renderDirectory"];
  const ready = body.readyToRender === true && required.every((name) => full.find((check) => check.name === name)?.status === "pass");
  return { testedOnWindows: true, readyToRender: ready, checks: full };
}

export function formatKidsDiagnosis(report: KidsDiagnostic) {
  const head = report.testedOnWindows
    ? report.readyToRender
      ? "Kids host check ran on Windows. The required tools passed."
      : "Kids host check ran on Windows. A required tool did not pass, so Blender was not started."
    : "Kids host check did not run on Windows. Blender was not started.";
  const lines = report.checks.map((check) => `${check.name}: ${check.status}. ${check.detail}`);
  return [head, ...lines].join("\n");
}

function readCheck(value: unknown): KidsCheck[] {
  if (!value || typeof value !== "object") return [];
  const record = value as { name?: unknown; status?: unknown; detail?: unknown };
  const name = typeof record.name === "string" ? record.name : "";
  const status = record.status === "pass" || record.status === "fail" || record.status === "not_tested" ? record.status : "not_tested";
  const raw = typeof record.detail === "string" && record.detail.trim() ? record.detail.trim() : "No detail was reported.";
  const detail = raw.length > 400 ? raw.slice(0, 400) : raw;
  if (!name) return [];
  return [{ name, status, detail }];
}

function failedParse(): KidsDiagnostic {
  return {
    testedOnWindows: false,
    readyToRender: false,
    checks: CHECK_NAMES.map((name) => ({
      name,
      status: "not_tested" as const,
      detail: "The Windows report could not be read, so this check did not run.",
    })),
  };
}

function runPowerShellDiagnostic(root: string) {
  const script = join(root, "python", "shorts_worker", "kids", "diagnose-kids-host.ps1");
  const result = spawnSync("powershell.exe", ["-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script], {
    cwd: root,
    encoding: "utf8",
    windowsHide: true,
    timeout: 60_000,
  });
  return { ok: !result.error && result.status === 0 && Boolean(result.stdout), stdout: result.stdout || "" };
}
