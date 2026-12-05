# Turn on GitHub Pages for this repository.
#
#   powershell -ExecutionPolicy Bypass -File tools\enable_pages.ps1
#
# Reuses the GitHub credential already stored by Git Credential Manager - the
# same one that just pushed. The token stays in a local variable: never
# printed, never written to disk, gone when the process exits. No admin rights.

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$FULL = 'ankitkumar-nps/nelcast'
$UA   = 'pages-setup'

try {
  $line = ("protocol=https`nhost=github.com`n`n" | git credential fill) |
          Where-Object { $_ -like 'password=*' } | Select-Object -First 1
  if (-not $line) { Write-Host 'No stored GitHub credential found.' -ForegroundColor Yellow; exit 2 }
  $H = @{ Authorization = ('Bearer ' + $line.Substring(9)); Accept = 'application/vnd.github+json' }

  $pages = $null
  try {
    $pages = Invoke-RestMethod -Uri "https://api.github.com/repos/$FULL/pages" -Headers $H -UserAgent $UA
    Write-Host 'GitHub Pages was already on.'
  } catch { }

  if (-not $pages) {
    $body = @{ source = @{ branch = 'main'; path = '/' }; build_type = 'legacy' } | ConvertTo-Json -Depth 5
    $pages = Invoke-RestMethod -Method Post -Uri "https://api.github.com/repos/$FULL/pages" `
             -Headers $H -UserAgent $UA -Body $body -ContentType 'application/json'
    Write-Host 'GitHub Pages enabled (branch main, path /).'
  }

  Write-Host ''
  Write-Host ('  Live at:  ' + $pages.html_url) -ForegroundColor Green
  Write-Host '  The first build takes about a minute.'
}
finally { $line = $null; $H = $null; [GC]::Collect() }
