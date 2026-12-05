# Unattended snapshot refresh. No prompts - reads the credential saved by
# setup_auto.ps1 and run by the scheduled task.
#
# The credential lives in your Windows profile, encrypted by DPAPI against
# YOUR account on THIS machine: no other user, and no other PC, can decrypt
# it. It is never written into the repo and never published.

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$CredPath = Join-Path $env:USERPROFILE '.np_tb_cred.xml'
$LogPath  = Join-Path $env:LOCALAPPDATA 'np-nelcast-refresh.log'

function Write-Log([string]$msg) {
  $line = ((Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '  ' + $msg)
  Add-Content -Path $LogPath -Value $line -Encoding utf8
  Write-Host $line
}

if (-not (Test-Path $CredPath)) {
  Write-Log 'no saved credential - run setup_auto.ps1 once first'
  exit 2
}

$cred = Import-Clixml -Path $CredPath
$env:TB_USER = $cred.UserName
$env:TB_PASS = $cred.GetNetworkCredential().Password

try {
  python tools\make_snapshot.py 2>&1 | ForEach-Object { Write-Log $_ }
  if ($LASTEXITCODE -ne 0) { Write-Log 'snapshot FAILED - nothing pushed'; exit 1 }

  git add data/snapshot.json
  git diff --cached --quiet
  if ($LASTEXITCODE -eq 0) {
    Write-Log 'snapshot unchanged - nothing to push'
  } else {
    git commit -m ('snapshot ' + (Get-Date -Format 'yyyy-MM-dd HH:mm')) | Out-Null
    git push origin main 2>&1 | ForEach-Object { Write-Log $_ }
    if ($LASTEXITCODE -ne 0) { Write-Log 'PUSH FAILED - committed locally only'; exit 1 }
    Write-Log 'published -> https://ankitkumar-nps.github.io/nelcast/'
  }
}
finally {
  $env:TB_PASS = $null
  $cred = $null
  [GC]::Collect()
}
