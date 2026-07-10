@echo off
title Create TalentSphere AI Desktop Shortcut
echo Creating desktop shortcut for TalentSphere AI...
powershell -ExecutionPolicy Bypass -File "%~dp0create_desktop_shortcut.ps1"
pause
