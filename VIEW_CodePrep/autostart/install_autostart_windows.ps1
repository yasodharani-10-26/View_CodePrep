# VIEW CodePrep - make the server start automatically with Windows (run via install_autostart_windows.bat)
$ErrorActionPreference = 'Stop'
$TaskName = 'VIEW CodePrep'
$Root = Split-Path -Parent $PSScriptRoot          # the CodePrep folder (one level above "autostart")
$Port = 8080

function Pause-Exit($code) { Write-Host ''; Read-Host 'Press Enter to close' | Out-Null; exit $code }

Write-Host '=============================================================='
Write-Host '  VIEW CodePrep - automatic start setup'
Write-Host '=============================================================='
Write-Host "  CodePrep folder: $Root"

if (-not (Test-Path (Join-Path $Root 'server.py'))) { Write-Host '  ERROR: server.py not found. Keep the "autostart" folder inside the CodePrep folder.' -ForegroundColor Red; Pause-Exit 1 }

# 1. find a real Python (not the Microsoft Store shortcut)
$py = $null
foreach ($c in @(Get-Command python.exe -All -ErrorAction SilentlyContinue)) {
    if ($c.Source -notmatch 'WindowsApps') { $py = $c.Source; break }
}
if (-not $py) {
    $cands = Get-ChildItem -Path "$env:LOCALAPPDATA\Programs\Python", 'C:\Program Files\Python*', 'C:\Python*' -Filter python.exe -Recurse -ErrorAction SilentlyContinue | Sort-Object FullName -Descending
    if ($cands) { $py = $cands[0].FullName }
}
if (-not $py) { Write-Host '  ERROR: Python was not found. Install Python 3 from python.org (tick "Add python.exe to PATH") and run this again.' -ForegroundColor Red; Pause-Exit 1 }
Write-Host "  Python: $py"

# 2. stop an old task / running copy so the port is free
if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
    Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host '  Removed the previous automatic-start task.'
}

# 3. runner script: restarts the server automatically if it ever stops, and writes a log.
#    It carries this user's PATH and compiler folders, so it works even when Windows starts it before anyone logs in.
New-Item -ItemType Directory -Force -Path (Join-Path $Root 'data') | Out-Null
$paths = @()
try {
    $found = & $py -c "import sys,os; sys.path.insert(0, r'$Root'); import judge; print(';'.join(os.path.dirname(judge.find_tool(t) or '') for t in ['gcc','g++','javac','java']))" 2>$null
    if ($found) { $paths += ($found -split ';' | Where-Object { $_ }) }
} catch {}
$paths += (Split-Path -Parent $py)
$paths += ([Environment]::ExpandEnvironmentVariables([Environment]::GetEnvironmentVariable('Path', 'Machine')) -split ';')
$paths += ([Environment]::ExpandEnvironmentVariables([Environment]::GetEnvironmentVariable('Path', 'User')) -split ';')
$fullPath = (($paths | Where-Object { $_ -and $_ -notmatch '[%!"]' } | Select-Object -Unique) -join ';')
$javaHome = $env:JAVA_HOME
$runner = Join-Path $PSScriptRoot 'run_codeprep_background.bat'
@"
@echo off
rem Started automatically by Windows Task Scheduler. Log: data\server.log
set "PATH=$fullPath"
set "LOCALAPPDATA=$env:LOCALAPPDATA"
$(if ($javaHome) { "set `"JAVA_HOME=$javaHome`"" })
cd /d "$Root"
:loop
echo [%date% %time%] starting CodePrep >> "data\server.log"
"$py" -u server.py --port $Port >> "data\server.log" 2>&1
echo [%date% %time%] CodePrep stopped, restarting in 10 seconds >> "data\server.log"
timeout /t 10 /nobreak > nul
goto loop
"@ | Set-Content -Path $runner -Encoding ASCII
Write-Host "  Created: $runner"

# 4. scheduled task: at computer start-up, never time out, restart on failure, also on battery
$action   = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument "/c `"$runner`"" -WorkingDirectory $Root
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) `
            -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew
$user = "$env:USERDOMAIN\$env:USERNAME"

Write-Host ''
Write-Host '  How should CodePrep start?'
Write-Host '    [1] Automatically when this computer is switched on - no password, no login needed  (recommended)'
Write-Host '    [2] Only after I log in to Windows'
$choice = Read-Host '  Type 1 or 2 and press Enter (just Enter = 1)'

if ($choice -ne '2') {
    # runs as the built-in Windows service account (SYSTEM) at boot, exactly like a background service
    $trigger   = New-ScheduledTaskTrigger -AtStartup
    $principal = New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\SYSTEM' -LogonType ServiceAccount -RunLevel Highest
    $mode = 'every time the computer is switched on, before anyone logs in'
} else {
    $trigger   = New-ScheduledTaskTrigger -AtLogOn -User $user
    $principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Highest
    $mode = "every time $user logs in"
}
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
Write-Host "  Task '$TaskName' created: CodePrep starts $mode." -ForegroundColor Green

# 5. firewall: let students on the LAN reach the port
try {
    Get-NetFirewallRule -DisplayName 'VIEW CodePrep' -ErrorAction SilentlyContinue | Remove-NetFirewallRule
    New-NetFirewallRule -DisplayName 'VIEW CodePrep' -Direction Inbound -Protocol TCP -LocalPort $Port -Action Allow -Profile Any | Out-Null
    Write-Host "  Firewall: port $Port opened for students on the network." -ForegroundColor Green
} catch { Write-Host "  Firewall rule could not be added: $($_.Exception.Message)" -ForegroundColor Yellow }

# 6. never sleep / hibernate while plugged in (the platform stops when the PC sleeps)
try {
    powercfg /change standby-timeout-ac 0 | Out-Null
    powercfg /change hibernate-timeout-ac 0 | Out-Null
    Write-Host '  Power: sleep and hibernate turned off while plugged in.' -ForegroundColor Green
} catch { Write-Host '  Could not change power settings - set Sleep to "Never" in Settings > System > Power.' -ForegroundColor Yellow }

# 7. start it now and check
Start-ScheduledTask -TaskName $TaskName
Write-Host ''
Write-Host '  Starting CodePrep in the background...'
$ok = $false
for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep -Seconds 2
    try { $r = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:$Port/api/config" -TimeoutSec 3; if ($r.StatusCode -eq 200) { $ok = $true; break } } catch {}
}
$ips = (Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue | Where-Object { $_.IPAddress -notmatch '^(127\.|169\.254\.)' -and $_.PrefixOrigin -ne 'WellKnown' }).IPAddress
Write-Host ''
if ($ok) {
    Write-Host '  SUCCESS - CodePrep is running in the background.' -ForegroundColor Green
    foreach ($ip in $ips) { Write-Host "  Students open:  http://$($ip):$Port" -ForegroundColor Cyan }
    Write-Host "  It will start by itself $mode. You do NOT need start_windows.bat any more."
} else {
    Write-Host "  CodePrep did not answer yet. Open $Root\data\server.log to see why." -ForegroundColor Yellow
    Write-Host '  (A common cause: start_windows.bat is still open in another window and is using the port - close it, then restart the PC.)'
}
Write-Host "  Log file: $Root\data\server.log"
Pause-Exit 0
