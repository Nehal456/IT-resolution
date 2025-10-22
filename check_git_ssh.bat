@echo off
chcp 65001 >nul
echo Checking Git and SSH installation...
echo.

git --version
if %errorlevel% neq 0 (
    echo ❌ Git is not installed!
    echo Please download Git from: https://git-scm.com/downloads
    pause
    exit
) else (
    echo ✅ Git is installed
)

ssh -V
if %errorlevel% neq 0 (
    echo ❌ SSH is not available!
) else (
    echo ✅ SSH is available
)

echo.
echo If Git is not installed, please install it first.
pause