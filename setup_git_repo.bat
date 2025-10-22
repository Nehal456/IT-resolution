@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo Setting up Git repository for IT Resolution Bot...
echo.

:: Check if .git folder exists
if exist .git (
    echo ❌ Git repository already exists!
    echo.
    git status
    pause
    exit
)

:: Initialize Git
git init
if %errorlevel% neq 0 (
    echo ❌ Failed to initialize Git repository
    pause
    exit
)

echo ✅ Git repository initialized

:: Create .gitignore file
echo Creating .gitignore file...
(
echo # Python
echo __pycache__/
echo *.py[cod]
echo *$py.class
echo *.so
echo .Python/
echo build/
echo develop-eggs/
echo dist/
echo downloads/
echo eggs/
echo .eggs/
echo lib/
echo lib64/
echo parts/
echo sdist/
echo var/
echo wheels/
echo *.egg-info/
echo .installed.cfg
echo *.egg
echo 
echo # Virtual environment
echo venv/
echo env/
echo .venv/
echo 
echo # Logs
echo *.log
echo logs/
echo 
echo # System
echo .DS_Store
echo Thumbs.db
echo 
echo # Project specific
echo historical_data.json
echo system_checkup.log
echo *.exe
echo dist/
echo build/
echo *.spec
) > .gitignore

echo ✅ .gitignore file created

:: Add all files to git
git add .
if %errorlevel% neq 0 (
    echo ❌ Failed to add files to Git
    pause
    exit
)

echo ✅ Files added to staging

:: Initial commit
git commit -m "Initial commit: IT Resolution Bot with AI integration"
if %errorlevel% neq 0 (
    echo ❌ Failed to make initial commit
    echo Please configure your Git identity first:
    echo git config --global user.name "Your Name"
    echo git config --global user.email "your.email@example.com"
    pause
    exit
)

echo ✅ Initial commit created
echo.
echo 📋 Next steps:
echo 1. Create a repository on GitHub
echo 2. Copy the SSH URL (git@github.com:username/repo.git)
echo 3. Run the add_remote.bat file
echo.
pause