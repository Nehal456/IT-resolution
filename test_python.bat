@echo off
echo Testing Python installation...
python --version
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH
    echo Please install Python from python.org
) else (
    echo Python is working correctly
)
pause