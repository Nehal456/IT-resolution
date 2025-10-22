@echo off
chcp 65001 >nul
title IT Resolution Bot Installer
echo ===============================================
echo    IT Resolution Bot Installation
echo ===============================================
echo.

:: Check if running as administrator
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Requesting administrator privileges...
    echo Set UAC = CreateObject^("Shell.Application"^) > "%temp%\getadmin.vbs"
    echo UAC.ShellExecute "%~s0", "", "", "runas", 1 >> "%temp%\getadmin.vbs"
    "%temp%\getadmin.vbs"
    del "%temp%\getadmin.vbs"
    exit /b
)

echo Administrator privileges confirmed.
echo.

:: Create installation directory
set INSTALL_DIR=%ProgramFiles%\IT_Resolution_Bot
if not exist "%INSTALL_DIR%" (
    echo Creating installation directory...
    mkdir "%INSTALL_DIR%"
)

:: Copy files
echo Copying files...
copy "it_resolution_bot.exe" "%INSTALL_DIR%\" >nul
copy "README.txt" "%INSTALL_DIR%\" >nul

:: Create desktop shortcut
echo Creating desktop shortcut...
set SCRIPT="%TEMP%\%RANDOM%-%RANDOM%-%RANDOM%-%RANDOM%.vbs"
echo Set oWS = WScript.CreateObject("WScript.Shell") > %SCRIPT%
echo sLinkFile = "%USERPROFILE%\Desktop\IT Resolution Bot.lnk" >> %SCRIPT%
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> %SCRIPT%
echo oLink.TargetPath = "%INSTALL_DIR%\it_resolution_bot.exe" >> %SCRIPT%
echo oLink.WorkingDirectory = "%INSTALL_DIR%" >> %SCRIPT%
echo oLink.Description = "IT Resolution Bot - System Diagnostic Tool" >> %SCRIPT%
echo oLink.Save >> %SCRIPT%
cscript /nologo %SCRIPT%
del %SCRIPT%

:: Add to PATH
echo Adding to system PATH...
setx PATH "%PATH%;%INSTALL_DIR%" /M

echo.
echo ===============================================
echo    Installation Completed Successfully!
echo ===============================================
echo.
echo The IT Resolution Bot has been installed to:
echo %INSTALL_DIR%
echo.
echo A shortcut has been created on your desktop.
echo.
echo Press any key to exit...
pause >nul