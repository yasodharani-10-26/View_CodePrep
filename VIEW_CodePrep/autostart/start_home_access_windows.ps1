# VIEW CodePrep - free internet link for home access (Cloudflare Quick Tunnel)
# Keeps a public https link to this computer's CodePrep, writes it to data\public_url.txt so the
# trainer dashboard, login page and "About" page show the current link, and restarts the tunnel if it drops.
param([switch]$Install, [switch]$Background, [string]$Cf = '')
$ErrorActionPreference = 'Continue'
$Root = Split-Path -Parent $PSScriptRoot
$Port = 8080
$UrlFile = Join-Path $Root 'data\public_url.txt'
$Log = Join-Path $Root 'data\home_access.log'
New-Item -ItemType Directory -Force -Path (Join-Path $Root 'data') | Out-Null

function Find-Cloudflared {
    $c = Get-Command cloudflared.exe -ErrorAction SilentlyContinue
    if ($c) { return $c.Source }
    foreach ($p in @("$env:ProgramFiles\cloudflared\cloudflared.exe", "${env:ProgramFiles(x86)}\cloudflared\cloudflared.exe")) { if (Test-Path $p) { return $p } }
    $w = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Filter cloudflared.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($w) { return $w.FullName }
    return $null
}

$cf = if ($Cf -and (Test-Path $Cf)) { $Cf } else { Find-Cloudflared }
if (-not $cf) {
    Write-Host '  cloudflared is not installed. Installing it with winget (one time)...'
    winget install --id Cloudflare.cloudflared -e --accept-source-agreements --accept-package-agreements | Out-Host
    $cf = Find-Cloudflared
    if (-not $cf) { Write-Host '  Could not install cloudflared. Download it from https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/ and run this again.' -ForegroundColor Red; if (-not $Background) { Read-Host 'Press Enter to close' }; exit 1 }
}

if ($Install) {
    $task = 'VIEW CodePrep Home Access'
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$PSCommandPath`" -Background -Cf `"$cf`"" -WorkingDirectory $Root
    $settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
    $principal = New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\SYSTEM' -LogonType ServiceAccount -RunLevel Highest
    Register-ScheduledTask -TaskName $task -Action $action -Trigger (New-ScheduledTaskTrigger -AtStartup) -Settings $settings -Principal $principal -Force | Out-Null
    Start-ScheduledTask -TaskName $task
    Write-Host '  Home access will now start automatically with the computer.' -ForegroundColor Green
    Write-Host '  The current link is shown on the trainer dashboard and the login page (it changes after each restart).'
    Start-Sleep 25
    if (Test-Path $UrlFile) { Write-Host "  Current home link: $(Get-Content $UrlFile)" -ForegroundColor Cyan }
    Read-Host 'Press Enter to close'; exit 0
}

while ($true) {
    if (Test-Path $UrlFile) { Remove-Item $UrlFile -Force -ErrorAction SilentlyContinue }
    $errLog = "$Log.err"
    $p = Start-Process -FilePath $cf -ArgumentList @('tunnel', '--no-autoupdate', '--url', "http://localhost:$Port") -RedirectStandardError $errLog -RedirectStandardOutput $Log -WindowStyle Hidden -PassThru
    $url = $null
    for ($i = 0; $i -lt 60 -and -not $url -and -not $p.HasExited; $i++) {
        Start-Sleep 1
        $txt = (Get-Content $errLog -Raw -ErrorAction SilentlyContinue) + (Get-Content $Log -Raw -ErrorAction SilentlyContinue)
        if ($txt -match 'https://[a-z0-9-]+\.trycloudflare\.com') { $url = $Matches[0] }
    }
    if ($url) {
        Set-Content -Path $UrlFile -Value $url -Encoding ASCII
        if (-not $Background) {
            Write-Host ''
            Write-Host '  =============================================================='
            Write-Host "   HOME ACCESS LINK:  $url" -ForegroundColor Cyan
            Write-Host '  =============================================================='
            Write-Host '  Students can open this link from home (mobile data or Wi-Fi).'
            Write-Host '  It is also shown on the trainer dashboard and the login page.'
            Write-Host '  Keep this window open. Closing it stops home access (college LAN still works).'
        }
    } elseif (-not $Background) { Write-Host '  Could not get a link yet (no internet?). Retrying...' -ForegroundColor Yellow }
    $p.WaitForExit()
    if (-not $Background) { Write-Host '  Tunnel stopped - restarting in 10 seconds...' -ForegroundColor Yellow }
    Start-Sleep 10
}
