# Run this ONCE, in a real PowerShell window. After it, the published page
# refreshes itself and you never type the password again.
#
#   powershell -ExecutionPolicy Bypass -File "C:/Users/krish/np-iot-status-pages/setup_auto.ps1"
#
# It does three things:
#   1. asks for your ThingsBoard login and password, once
#   2. saves them encrypted by Windows DPAPI against YOUR account on THIS
#      machine - no other user and no other PC can decrypt the file, and it
#      lives in your profile, never in the repo
#   3. proves it works by doing a real refresh, then schedules it every 15 min
#
# No administrator rights needed: the task runs as you, in your session.

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$CredPath = Join-Path $env:USERPROFILE '.np_tb_cred.xml'
$TaskName = 'NelcastSnapshotRefresh'
$Runner   = Join-Path $PSScriptRoot 'auto_refresh.ps1'

Write-Host ''
Write-Host '  Nelcast snapshot - one-time setup' -ForegroundColor Cyan
Write-Host '  ---------------------------------'

# A prompt cannot be answered in a non-interactive shell, and asking
# [Environment]::UserInteractive does not detect that. Try it and catch.
function Read-Answer {
  param([string]$Prompt, [switch]$Secret)
  try {
    if ($Secret) { return Read-Host $Prompt -AsSecureString }
    return Read-Host $Prompt
  } catch {
    Write-Host ''
    Write-Host '  This shell cannot show a prompt (it is non-interactive).' -ForegroundColor Yellow
    Write-Host '  Open a normal PowerShell window and run it there.' -ForegroundColor Yellow
    exit 2
  }
}

# --- 1. credential ---------------------------------------------------------
$user = Read-Answer '  ThingsBoard login'
if ([string]::IsNullOrWhiteSpace($user)) {
  Write-Host '  No login entered - stopping.' -ForegroundColor Yellow; exit 2
}
$sec = Read-Answer ('  Password for ' + $user) -Secret
if (-not $sec -or $sec.Length -eq 0) {
  Write-Host '  No password entered - stopping.' -ForegroundColor Yellow; exit 2
}

New-Object System.Management.Automation.PSCredential($user, $sec) |
  Export-Clixml -Path $CredPath
Write-Host ''
Write-Host ('  [1/3] credential saved, DPAPI-encrypted for this account only')
Write-Host ('        ' + $CredPath)

# --- 2. prove it works before scheduling anything --------------------------
Write-Host '  [2/3] test run'
& powershell -NoProfile -ExecutionPolicy Bypass -File $Runner
if ($LASTEXITCODE -ne 0) {
  Write-Host ''
  Write-Host '  The test run failed, so nothing was scheduled. The lines above' -ForegroundColor Red
  Write-Host '  say why - most often a wrong password. Fix it and run this again.' -ForegroundColor Red
  Remove-Item $CredPath -ErrorAction SilentlyContinue
  exit 1
}

# --- 3. schedule -----------------------------------------------------------
Write-Host '  [3/3] scheduling every 15 minutes'
$action  = New-ScheduledTaskAction -Execute 'powershell.exe' `
             -Argument ('-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "' + $Runner + '"')
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(2) `
             -RepetitionInterval (New-TimeSpan -Minutes 15)
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable `
             -DontStopIfGoingOnBatteries -AllowStartIfOnBatteries `
             -ExecutionTimeLimit (New-TimeSpan -Minutes 10)

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger `
  -Settings $settings -Force `
  -Description 'Refresh the Nelcast Pedapariya status snapshot and publish it.' | Out-Null

Write-Host ''
Write-Host '  Done. The page now refreshes itself every 15 minutes.' -ForegroundColor Green
Write-Host '  https://ankitkumar-nps.github.io/nelcast/'
Write-Host ''
Write-Host ('  log       : ' + (Join-Path $env:LOCALAPPDATA 'np-nelcast-refresh.log'))
Write-Host  '  stop it   : Unregister-ScheduledTask -TaskName NelcastSnapshotRefresh -Confirm:$false'
Write-Host ('  forget pw : Remove-Item "' + $CredPath + '"')
