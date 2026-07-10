@echo off
title Launch TalentSphere AI App
echo Launching TalentSphere AI Platform in App Mode...

:: Detect Microsoft Edge and run in standalone borderless window
set "EDGE_PATH=C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if exist "%EDGE_PATH%" (
    start "" "%EDGE_PATH%" --app=http://localhost:5173 --window-size=1280,800
) else (
    start "" msedge --app=http://localhost:5173 --window-size=1280,800
)
