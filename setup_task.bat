@echo off
echo Setting up Windows Task Scheduler to run Spotlight Downloader daily...
set TASK_NAME=Spotlight_AI_Downloader
set SCRIPT_PATH=%~dp0run_spotlight.bat

schtasks /create /tn "%TASK_NAME%" /tr "\"%SCRIPT_PATH%\"" /sc daily /st 12:00 /ru "%USERNAME%" /f

if %ERRORLEVEL% == 0 (
    echo Successfully created scheduled task "%TASK_NAME%".
    echo It will run daily at 12:00 PM.
) else (
    echo Failed to create scheduled task. Please run this script as Administrator.
)
pause
