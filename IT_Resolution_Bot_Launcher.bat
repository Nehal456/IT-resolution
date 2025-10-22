@echo off
chcp 65001 >nul
cd /d "%~dp0"

:: Enable ANSI colors
reg add HKCU\Console /v VirtualTerminalLevel /t REG_DWORD /d 1 /f >nul 2>&1

title IT Resolution Bot Launcher
color 0A
mode con: cols=80 lines=30

:: Error handling - create a log file
set LOGFILE=launcher_log.txt
echo Launcher started at %date% %time% > %LOGFILE%

:MAIN_MENU
cls
echo.
echo    ╔══════════════════════════════════════════════════════════╗
echo    ║                 IT RESOLUTION BOT LAUNCHER               ║
echo    ╚══════════════════════════════════════════════════════════╝
echo.
echo    [1] Quick System Scan
echo    [2] Full System Analysis  
echo    [3] Health Check
echo    [4] View Reports
echo    [5] Open Folder
echo    [6] Schedule Task
echo    [7] Exit
echo.
set /p choice="Select option (1-7): "

if "%choice%"=="" (
    echo Please enter a valid number
    timeout /t 2 >nul
    goto MAIN_MENU
)

if "%choice%"=="1" goto QUICK_SCAN
if "%choice%"=="2" goto FULL_SCAN
if "%choice%"=="3" goto HEALTH_CHECK
if "%choice%"=="4" goto VIEW_REPORT
if "%choice%"=="5" goto OPEN_FOLDER
if "%choice%"=="6" goto SCHEDULE_TASK
if "%choice%"=="7" goto EXIT

echo Invalid option: %choice%
timeout /t 2 >nul
goto MAIN_MENU

:QUICK_SCAN
echo Running quick scan...
echo Quick scan started at %time% >> %LOGFILE%
python it_resolution_bot.py --quick
if %errorlevel% neq 0 (
    echo ERROR: Quick scan failed >> %LOGFILE%
    echo Error: Quick scan failed! Check python installation.
) else (
    echo Quick scan completed successfully >> %LOGFILE%
)
pause
goto MAIN_MENU

:FULL_SCAN
echo Running full analysis...
echo Full analysis started at %time% >> %LOGFILE%
python it_resolution_bot.py --full
if %errorlevel% neq 0 (
    echo ERROR: Full analysis failed >> %LOGFILE%
    echo Error: Full analysis failed!
) else (
    echo Full analysis completed successfully >> %LOGFILE%
)
pause
goto MAIN_MENU

:HEALTH_CHECK
echo Running health check...
echo Health check started at %time% >> %LOGFILE%
if exist health_check.py (
    python health_check.py
) else (
    echo Health check module not found. Using basic check.
    python it_resolution_bot.py --health
)
if %errorlevel% neq 0 (
    echo ERROR: Health check failed >> %LOGFILE%
    echo Error: Health check failed!
) else (
    echo Health check completed successfully >> %LOGFILE%
)
pause
goto MAIN_MENU

:VIEW_REPORT
echo Opening report...
if exist system_report.txt (
    notepad system_report.txt
) else (
    echo No report found. Please run a scan first.
)
pause
goto MAIN_MENU

:OPEN_FOLDER
echo Opening folder...
explorer .
pause
goto MAIN_MENU

:SCHEDULE_TASK
echo Scheduling task...
echo Scheduling attempt at %time% >> %LOGFILE%
schtasks /create /tn "IT Resolution Bot Scan" /tr "python \"%~dp0it_resolution_bot.py\" --quiet" /sc daily /st 10:00 /rl HIGHEST 2>> %LOGFILE%
if %errorlevel% neq 0 (
    echo ERROR: Task scheduling failed >> %LOGFILE%
    echo Error: Could not schedule task. Run as Administrator.
) else (
    echo Task scheduled successfully >> %LOGFILE%
    echo Task scheduled successfully!
)
pause
goto MAIN_MENU

:EXIT
echo Exiting...
echo Launcher closed at %date% %time% >> %LOGFILE%
exit