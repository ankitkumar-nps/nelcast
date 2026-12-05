# One command. Prompts for the ThingsBoard password, refreshes the snapshot,
# commits and pushes. The password is typed by you, masked, held only in this
# process, and cleared on the way out - it never reaches a command line, a
# file, the repo or the published page.
#
# Run it in a REAL PowerShell window. A prompt cannot be typed into a
# non-interactive shell, and if you launch it through a bash-style prompt the
# backslashes in the path get eaten. Use forward slashes if in doubt:
#
#   powershell -ExecutionPolicy Bypass -File "C:/Users/krish/np-iot-status-pages/go.ps1"

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

Write-Host ''
Write-Host '  Nelcast snapshot refresh' -ForegroundColor Cyan
Write-Host '  ------------------------'

# --- step 0: is anyone actually at the keyboard? ---------------------------
if (-not [Environment]::UserInteractive) {
  Write-Host ''
  Write-Host '  This shell is not interactive, so the password prompt cannot be' -ForegroundColor Yellow
  Write-Host '  answered. Open a normal PowerShell window and run it there.' -ForegroundColor Yellow
  exit 2
}

if (-not $env:TB_USER) { $env:TB_USER = Read-Host '  ThingsBoard login' }
if ([string]::IsNullOrWhiteSpace($env:TB_USER)) {
  Write-Host '  No login entered - stopping.' -ForegroundColor Yellow; exit 2
}

$sec = Read-Host ('  Password for ' + $env:TB_USER) -AsSecureString
if (-not $sec -or $sec.Length -eq 0) {
  Write-Host '  No password entered - stopping.' -ForegroundColor Yellow; exit 2
}
$env:TB_PASS = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
                 [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))

try {
  # --- step 1: python present? --------------------------------------------
  Write-Host ''
  Write-Host '  [1/3] checking python'
  $py = (Get-Command python -ErrorAction SilentlyContinue)
  if (-not $py) {
    Write-Host '  python is not on PATH. Install it or run make_snapshot.py yourself.' -ForegroundColor Red
    exit 1
  }
  Write-Host ('        ' + $py.Source)

  # --- step 2: pull the snapshot ------------------------------------------
  Write-Host '  [2/3] reading ThingsBoard'
  python tools\make_snapshot.py
  if ($LASTEXITCODE -ne 0) {
    Write-Host ''
    Write-Host '  Snapshot failed - nothing was pushed. The message above says why.' -ForegroundColor Red
    exit 1
  }

  # --- step 3: publish -----------------------------------------------------
  Write-Host '  [3/3] publishing'
  git add data/snapshot.json
  git diff --cached --quiet
  if ($LASTEXITCODE -eq 0) {
    Write-Host '        snapshot unchanged - nothing to push.'
  } else {
    git commit -m ('snapshot ' + (Get-Date -Format 'yyyy-MM-dd HH:mm')) | Out-Null
    git push origin main
    if ($LASTEXITCODE -ne 0) {
      Write-Host '  Push failed - the snapshot is committed locally but not live.' -ForegroundColor Red
      exit 1
    }
    Write-Host ''
    Write-Host '  Done.  https://ankitkumar-nps.github.io/nelcast/' -ForegroundColor Green
    Write-Host '  Boards fill in about a minute.'
  }
}
finally {
  $env:TB_PASS = $null; $sec = $null; [GC]::Collect()
}
