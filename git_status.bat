@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo IT Resolution Bot - Git Status
echo =============================
echo.

if not exist .git (
    echo ❌ Not a Git repository
    echo Run setup_git_repo.bat to initialize
    pause
    exit
)

echo 📊 Repository status:
git status
echo.

echo 🌿 Branch: 
git branch --show-current
echo.

echo 📡 Remote:
git remote -v
echo.

echo 📦 Unpushed commits:
git log --oneline origin/main..main 2>nul
if %errorlevel% neq 0 (
    git log --oneline origin/master..master 2>nul
)
echo.

pause