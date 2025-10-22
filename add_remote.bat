@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo Adding GitHub remote repository...
echo.

set /p repo_url="Enter your GitHub SSH URL (git@github.com:username/repo.git): "

:: Remove existing remote if any
git remote remove origin 2>nul

:: Add new remote
git remote add origin %repo_url%
if %errorlevel% neq 0 (
    echo ❌ Failed to add remote repository
    pause
    exit
)

echo ✅ Remote repository added: %repo_url%

:: Verify remote
git remote -v
echo.

:: Test SSH connection
echo Testing SSH connection to GitHub...
ssh -T git@github.com
echo.

echo 📋 Ready to push! Run push_to_github.bat to upload your code.
echo.
pause