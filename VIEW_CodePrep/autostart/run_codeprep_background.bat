@echo off
rem Started automatically by Windows Task Scheduler. Log: data\server.log
set "PATH=C:\Program Files (x86)\Dev-Cpp\MinGW64\bin;C:\Program Files\Java\jdk1.8.0_152\bin;C:\ProgramData\Oracle\Java\javapath;C:\Python310;C:\Python310\Scripts\;C:\Python310\;C:\WINDOWS\system32;C:\WINDOWS;C:\WINDOWS\System32\Wbem;C:\WINDOWS\System32\WindowsPowerShell\v1.0\;C:\WINDOWS\System32\OpenSSH\;C:\ProgramData\chocolatey\bin;C:\Users\Windows\AppData\Local\Tesseract-OCR;D:\source_img\poppler-22.04.0\Library\bin;C:\Program Files (x86)\cloudflared\;C:\Program Files\MySQL\MySQL Shell 8.0\bin\;C:\Users\Windows\anaconda3;C:\Users\Windows\anaconda3\Library\mingw-w64\bin;C:\Users\Windows\anaconda3\Library\usr\bin;C:\Users\Windows\anaconda3\Library\bin;C:\Users\Windows\anaconda3\Scripts;C:\Users\Windows\AppData\Local\Microsoft\WindowsApps;C:\Program Files\JetBrains\PyCharm 2020.1.3\bin;C:\Users\Windows\AppData\Local\Programs\Microsoft VS Code\bin;C:\Users\Windows\AppData\Local\Python\bin;C:\Users\Windows\AppData\Local\Programs\Microsoft VS Code\bin\copilot-shim"
set "LOCALAPPDATA=C:\Users\Windows\AppData\Local"
set "JAVA_HOME=C:\Program Files\Java\jdk1.8.0_152"
cd /d "C:\Users\Windows\Desktop\Infosys Training\Practice Papers\Final_Version\VIEW_CodePrep"
:loop
echo [%date% %time%] starting CodePrep >> "data\server.log"
"C:\Python310\python.exe" -u server.py --port 8080 >> "data\server.log" 2>&1
echo [%date% %time%] CodePrep stopped, restarting in 10 seconds >> "data\server.log"
timeout /t 10 /nobreak > nul
goto loop
