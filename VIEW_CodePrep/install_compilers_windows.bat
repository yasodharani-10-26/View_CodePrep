@echo off
REM Installs the C/C++ compiler (WinLibs GCC) and Java JDK using Windows Package Manager (winget).
REM Right-click this file and choose "Run as administrator". Needs internet once.
echo Installing GCC / G++ (WinLibs)...
winget install -e --id BrechtSanders.WinLibs.POSIX.UCRT --accept-source-agreements --accept-package-agreements
echo Installing Java JDK 21 (Eclipse Temurin)...
winget install -e --id EclipseAdoptium.Temurin.21.JDK --accept-source-agreements --accept-package-agreements
echo.
echo Done. CLOSE this window, then start CodePrep again with start_windows.bat.
echo If winget is not found, install "App Installer" from the Microsoft Store, or follow SETUP_GUIDE.md section 3.
pause
