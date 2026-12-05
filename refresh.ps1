# Refresh the published snapshot and push it.
#
#   $env:TB_USER = 'you@nowpurchase.com'
#   $env:TB_PASS = '<password>'
#   powershell -ExecutionPolicy Bypass -File refresh.ps1
#
# The credentials stay in this shell. Nothing but the resulting data is committed.

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

if (-not $env:TB_USER -or -not $env:TB_PASS) {
  Write-Host "Set TB_USER and TB_PASS first, then run this again." -ForegroundColor Yellow
  exit 2
}

python tools\make_snapshot.py
if ($LASTEXITCODE -ne 0) { Write-Host "Snapshot failed - nothing pushed." -ForegroundColor Red; exit 1 }

git add data/snapshot.json
if (git diff --cached --quiet) {
  Write-Host "Snapshot unchanged - nothing to push."
} else {
  git commit -m ("snapshot " + (Get-Date -Format 'yyyy-MM-dd HH:mm'))
  git -c credential.interactive=false -c credential.guiPrompt=false push origin main
  Write-Host "Pushed. GitHub Pages republishes in about a minute." -ForegroundColor Green
}
