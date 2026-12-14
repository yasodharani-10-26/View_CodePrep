@echo off
rem VIEW CodePrep - give students a link that works from home (double-click)
rem Add "install" to start it automatically with the computer:  start_home_access_windows.bat install
if /i "%~1"=="install" (
  net session >nul 2>&1
  if errorlevel 1 ( powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -ArgumentList install -Verb RunAs" & exit /b )
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_home_access_windows.ps1" -Install
  exit /b
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_home_access_windows.ps1"
