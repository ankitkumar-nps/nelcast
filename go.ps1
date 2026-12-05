# One command. Prompts for the ThingsBoard password, refreshes the snapshot,
# commits and pushes. The password is typed by you, masked, held only in this
# process, and cleared on the way out - it never reaches a command line, a
# file, the repo or the published page.
#
#   powershell -ExecutionPolicy Bypass -File C:\Users\krish\np-iot-status-pages\go.ps1

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

if (-not $env:TB_USER) { $env:TB_USER = Read-Host 'ThingsBoard login' }
$sec = Read-Host ('Password for ' + $env:TB_USER) -AsSecureString
$env:TB_PASS = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
                 [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))

try {
  python tools\make_snapshot.py
  if ($LASTEXITCODE -ne 0) { Write-Host 'Snapshot failed - nothing pushed.' -ForegroundColor Red; exit 1 }

  git add data/snapshot.json
  git diff --cached --quiet
  if ($LASTEXITCODE -eq 0) {
    Write-Host 'Snapshot unchanged - nothing to push.'
  } else {
    git commit -m ('snapshot ' + (Get-Date -Format 'yyyy-MM-dd HH:mm'))
    git push origin main
    Write-Host ''
    Write-Host '  https://ankitkumar-nps.github.io/nelcast/' -ForegroundColor Green
    Write-Host '  Boards fill in about a minute.'
  }
}
finally {
  $env:TB_PASS = $null; $sec = $null; [GC]::Collect()
}
