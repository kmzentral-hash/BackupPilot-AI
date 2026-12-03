@echo off
setlocal
call "%~dp0backuppilot-app\start.bat" %*
exit /b %errorlevel%
