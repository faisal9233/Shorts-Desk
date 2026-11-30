const MARKER = "### SHORTS-DESK-INSTALL";
export const INSTALLER_VERSION = "6";

export function newestApprovedCommit(states: Array<"success" | "pending" | "failure" | "missing" | "unavailable">) {
  const index = states.indexOf("success");
  return index === -1 ? null : index;
}

export function buildInstallerScript(install: string, library: string) {
  const marker = "# task-library";
  if (!install.includes(marker)) return `${library.trim()}\n${install}`;
  return install.replace(marker, library.trim());
}

export function buildInstallerCmd(origin: string, script: string) {
  if (script.includes(MARKER)) return null;
  let url: URL;
  try {
    url = new URL(origin);
  } catch {
    return null;
  }
  const local = url.hostname === "localhost" || url.hostname === "127.0.0.1";
  if (url.username || url.password || url.search || url.hash || url.pathname !== "/") return null;
  if (url.protocol !== "https:" && !(local && url.protocol === "http:")) return null;
  const dashboard = url.origin;
  const lines = [
    "@echo off",
    "setlocal",
    `set "DASHBOARD=${dashboard}"`,
    "powershell.exe -NoProfile -ExecutionPolicy Bypass -Command \"& { $c = Get-Content -LiteralPath '%~f0'; $i = [array]::IndexOf($c, '### SHORTS-DESK-INSTALL'); if ($i -lt 0) { exit 1 }; $p = Join-Path $env:TEMP 'shorts-desk-install.ps1'; [IO.File]::WriteAllLines($p, [string[]]($c[($i + 1)..($c.Length - 1)])); & $p -Dashboard '%DASHBOARD%'; if (-not $?) { exit 1 }; exit 0 }\"",
    "set EXITCODE=%ERRORLEVEL%",
    "if not %EXITCODE%==0 pause",
    "exit /b %EXITCODE%",
    MARKER,
    script.replace(/^\uFEFF/, "").replace(/\r?\n/g, "\n").replace(/\n/g, "\r\n").replace(/\r\n$/, ""),
  ];
  return `${lines.join("\r\n")}\r\n`;
}
