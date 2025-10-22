@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo Pushing IT Resolution Bot to GitHub...
echo.

:: Check if remote exists
git remote get-url origin >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ No remote repository configured!
    echo Please run add_remote.bat first
    pause
    exit
)

echo 📦 Pushing code to GitHub...
git push -u origin main
if %errorlevel% neq 0 (
    echo ❌ Push failed! Trying with master branch...
    git push -u origin master
    if %errorlevel% neq 0 (
        echo ❌ Push failed!
        echo Possible issues:
        echo 1. SSH key not added to GitHub
        echo 2. Repository doesn't exist
        echo 3. Network issues
        pause
        exit
    )
)

echo.
echo 🎉 SUCCESS! Your IT Resolution Bot is now on GitHub!
echo.
echo 📋 Repository URL: 
git remote get-url origin
echo.
pause