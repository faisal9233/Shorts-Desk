$ErrorActionPreference = "Stop"
Set-Location (Resolve-Path (Join-Path $PSScriptRoot ".."))

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
  Write-Host "Install Node.js 22 or newer from https://nodejs.org, then open a new PowerShell window."
  exit 1
}

Write-Host "Enter the Render value named WORKER_TOKEN. Asterisks hide it. Do not paste it into chat."
$secure = Read-Host -AsSecureString "WORKER_TOKEN"
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try {
  $token = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
} finally {
  [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
  $secure.Dispose()
}

$env:SHORTS_WORKER_TOKEN_UPDATE = $token
$token = $null
try {
  npx tsx scripts/update-worker-token.ts
  if ($null -eq $LASTEXITCODE) { exit 1 }
  exit $LASTEXITCODE
} finally {
  Remove-Item Env:SHORTS_WORKER_TOKEN_UPDATE -ErrorAction SilentlyContinue
}
