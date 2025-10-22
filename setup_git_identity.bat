@echo off
chcp 65001 >nul
echo Setting up Git identity...
echo.

set /p name="Enter your name: "
set /p email="Enter your email: "

git config --global user.name "%name%"
git config --global user.email "%email%"

echo.
echo ✅ Git identity configured:
git config --global user.name
git config --global user.email
echo.
pause