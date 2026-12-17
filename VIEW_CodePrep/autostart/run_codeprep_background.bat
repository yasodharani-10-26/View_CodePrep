@echo off
rem Started automatically by Windows Task Scheduler. Log: data\server.log
set "PATH=C:\Program Files (x86)\Dev-Cpp\MinGW64\bin;C:\Program Files\Eclipse Adoptium\jdk-25.0.5.10002-hotspot\bin;C:\Program Files\Python312;C:\Program Files\Python312\Scripts\;C:\Program Files\Python312\;C:\Program Files (x86)\Common Files\Oracle\Java\javapath;C:\windows\system32;C:\windows;C:\windows\System32\Wbem;C:\windows\System32\WindowsPowerShell\v1.0\;C:\windows\System32\OpenSSH\;C:\Program Files\dotnet\;C:\Program Files (x86)\HP\HP OCR\DB_Lib\;C:\Program Files\HP\Common\HPDestPlgIn\;C:\Program Files (x86)\HP\Common\HPDestPlgIn\;C:\Program Files\Git\cmd;C:\Users\VIEWCAMPUS\AppData\Local\Microsoft\WindowsApps;C:\Users\VIEWCAMPUS\AppData\Local\Python\bin;C:\Users\VIEWCAMPUS\AppData\Local\Programs\Microsoft VS Code\bin;C:\Users\VIEWCAMPUS\AppData\Local\GitHubCopilotCLI\;C:\Users\VIEWCAMPUS\AppData\Local\Programs\Microsoft VS Code\bin\copilot-shim"
set "LOCALAPPDATA=C:\Users\VIEWCAMPUS\AppData\Local"

cd /d "E:\Final_Version - Copy\VIEW_CodePrep"
:loop
echo [%date% %time%] starting CodePrep >> "data\server.log"
"C:\Program Files\Python312\python.exe" -u server.py --port 8080 >> "data\server.log" 2>&1
echo [%date% %time%] CodePrep stopped, restarting in 10 seconds >> "data\server.log"
timeout /t 10 /nobreak > nul
goto loop
