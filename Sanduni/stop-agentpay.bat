@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\stop-agentpay.ps1" %*
set "exitCode=%errorlevel%"
pause
exit /b %exitCode%
