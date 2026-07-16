@echo off
echo AI Job Agent - Automated System
echo ================================

REM Start the backend
start python main.py
timeout /t 5

REM Start job monitor
echo Starting job monitoring service...
python job_monitor.py

pause