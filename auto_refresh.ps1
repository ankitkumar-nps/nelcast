# Unattended snapshot refresh. No prompts - reads the credential saved by
# setup_auto.ps1 (or by Get-Credential | Export-Clixml) and run by the
# scheduled task NelcastSnapshotRefresh.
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
  try { Add-Content -Path $LogPath -Value $line -Encoding utf8 } catch { }
  Write-Host $line
}

# PowerShell 5.1 wraps a native command's stderr in an ErrorRecord, and with
# ErrorActionPreference = Stop that becomes a TERMINATING error - the script
# dies before it can log anything, and the task just reports exit 1. So every
# native call is made with Continue in force, and its exit code read back.
function Invoke-Native {
  param([Parameter(Mandatory)][scriptblock]$Cmd, [switch]$Quiet)
  $prev = $ErrorActionPreference
  $ErrorActionPreference = 'Continue'
  try {
    $out  = & $Cmd 2>&1
    $code = $LASTEXITCODE
  } finally {
    $ErrorActionPreference = $prev
  }
  if (-not $Quiet) {
    foreach ($line in $out) {
      # git and python write ordinary progress to stderr, which 2>&1 turns
      # into ErrorRecords. Logging those with Out-String dumps a full
      # PowerShell error block - red, five lines, and alarming for what is
      # usually just "To https://github.com/...". Take the message only.
      if ($line -is [System.Management.Automation.ErrorRecord]) {
        $s = [string]$line.Exception.Message
      } else {
        $s = [string]$line
      }
      $s = $s.Trim()
      if ($s) { Write-Log ('    ' + $s) }
    }
  }
  return $code
}

if (-not (Test-Path $CredPath)) {
  Write-Log 'no saved credential - run setup_auto.ps1 once first'
  exit 2
}

$cred = Import-Clixml -Path $CredPath
$env:TB_USER = $cred.UserName
$env:TB_PASS = $cred.GetNetworkCredential().Password

try {
  $code = Invoke-Native { python tools\make_snapshot.py }
  if ($code -ne 0) { Write-Log 'snapshot FAILED - nothing pushed'; exit 1 }

  Invoke-Native { git add data/snapshot.json } -Quiet | Out-Null
  $dirty = Invoke-Native { git diff --cached --quiet } -Quiet

  if ($dirty -eq 0) {
    Write-Log 'snapshot unchanged - nothing to push'
  } else {
    $msg = 'snapshot ' + (Get-Date -Format 'yyyy-MM-dd HH:mm')
    Invoke-Native { git commit -m $msg } -Quiet | Out-Null
    $pushed = Invoke-Native { git push origin main }
    if ($pushed -ne 0) { Write-Log 'PUSH FAILED - committed locally only'; exit 1 }
    Write-Log 'published -> https://ankitkumar-nps.github.io/nelcast/'
  }
}
finally {
  $env:TB_PASS = $null
  $cred = $null
  [GC]::Collect()
}
