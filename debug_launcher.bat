@echo off
echo IT Resolution Bot Debug Mode
echo ============================
echo.
echo Current directory: %CD%
echo.
echo Files in directory:
dir /b
echo.
echo Python test:
python --version
echo Python exit code: %errorlevel%
echo.
echo Press any key to check health check...
pause
echo.
if exist health_check.py (
    echo Health check found, testing...
    python health_check.py
) else (
    echo health_check.py not found
)
echo.
echo Press any key to exit...
pause