@echo off
rem VIEW CodePrep - stop the background server and turn off automatic start
net session >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
 "foreach ($t in 'VIEW CodePrep','VIEW CodePrep Home Access') { Stop-ScheduledTask -TaskName $t -EA SilentlyContinue; Unregister-ScheduledTask -TaskName $t -Confirm:$false -EA SilentlyContinue };" ^
 "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -match 'run_codeprep_background|server\.py --port|cloudflared.*trycloudflare|cloudflared.*tunnel|start_home_access' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -EA SilentlyContinue };" ^
 "Write-Host 'CodePrep background server stopped and automatic start removed.' -ForegroundColor Green"
pause
