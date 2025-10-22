@echo off
chcp 65001 >nul
echo Generating SSH key for GitHub...
echo.

set /p email="Enter your GitHub email address: "
echo Generating SSH key for %email%

ssh-keygen -t ed25519 -C "%email%"

echo.
echo ✅ SSH key generated!
echo.
echo 📋 Now you need to add the SSH key to your GitHub account:
echo 1. Open: C:\Users\%username%\.ssh\id_ed25519.pub
echo 2. Copy the entire contents
echo 3. Go to: https://github.com/settings/keys
echo 4. Click "New SSH key"
echo 5. Paste your key and save
echo.
pause