@echo off
rem VIEW CodePrep - restart the background server (use after copying new files)
net session >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
 "$t='VIEW CodePrep'; Stop-ScheduledTask -TaskName $t -EA SilentlyContinue;" ^
 "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -match 'run_codeprep_background|server\.py --port' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -EA SilentlyContinue };" ^
 "Start-Sleep 2; Start-ScheduledTask -TaskName $t; Write-Host 'CodePrep restarted.' -ForegroundColor Green"
pause
