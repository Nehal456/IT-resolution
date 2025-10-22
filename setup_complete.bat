@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo IT Resolution Bot - Complete Git Setup
echo ======================================
echo.

:: Step 1: Check Git
echo [1/5] Checking Git installation...
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Please install Git first: https://git-scm.com/downloads
    pause
    exit
)
echo ✅ Git is installed

:: Step 2: Setup identity if needed
echo [2/5] Checking Git identity...
git config --global user.name >nul 2>&1
if %errorlevel% neq 0 (
    echo ℹ️  Git identity not set, running setup...
    call setup_git_identity.bat
)

:: Step 3: Initialize repo
echo [3/5] Initializing Git repository...
if not exist .git (
    call setup_git_repo.bat
) else (
    echo ✅ Git repository already exists
)

:: Step 4: Check remote
echo [4/5] Checking remote repository...
git remote get-url origin >nul 2>&1
if %errorlevel% neq 0 (
    echo ℹ️  No remote configured
    echo Please:
    echo 1. Create repository on GitHub
    echo 2. Run add_remote.bat
) else (
    echo ✅ Remote repository configured
    git remote -v
)

:: Step 5: Ready status
echo [5/5] Setup complete!
echo.
echo 📋 Next steps:
if not exist .git (
    echo 1. Run setup_git_repo.bat
) else (
    git remote get-url origin >nul 2>&1
    if %errorlevel% neq 0 (
        echo 1. Create repository on GitHub
        echo 2. Run add_remote.bat
        echo 3. Run push_to_github.bat
    ) else (
        echo 1. Run push_to_github.bat to upload code
    )
)
echo.
pause