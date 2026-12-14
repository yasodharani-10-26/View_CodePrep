@echo off
cd /d "%~dp0"
echo Starting CodePrep... keep this window open during practice and exams.
python server.py --port 8080
pause
