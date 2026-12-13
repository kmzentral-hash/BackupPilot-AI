@echo off
setlocal EnableExtensions DisableDelayedExpansion
if not exist "%~dp0backuppilot-app\start.bat" (
  >&2 echo BackupPilot AI: Anwendungsstarter fehlt.
  exit /b 1
)
rem Ohne CALL weiterreichen, damit Argumente nicht erneut expandiert werden.
"%~dp0backuppilot-app\start.bat" %*
