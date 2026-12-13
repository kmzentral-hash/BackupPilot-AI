@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "ERRORLEVEL="
if not exist "%~dp0bootstrap.py" (
  >&2 echo BackupPilot AI: bootstrap.py fehlt.
  exit /b 1
)
pushd "%~dp0" || (
  >&2 echo BackupPilot AI: Anwendungsordner nicht erreichbar.
  exit /b 1
)

rem Nur vorhandene Python-Laufzeiten nutzen; keine Installationsversuche.
set "PYLAUNCHER_ALLOW_INSTALL="
set "PYLAUNCHER_ALWAYS_INSTALL="
set "PYLAUNCHER_DRYRUN="
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"

for /f "delims=" %%P in ('"%SystemRoot%\System32\where.exe" $PATH:py.exe 2^>nul') do (
  "%%P" -3 -I -B -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
  if errorlevel 0 if not errorlevel 1 (
    set "BPP_PYTHON=%%P"
    goto run_py
  )
)

rem Leere App-Installer-Aliase fuer python.exe koennen den Store oeffnen.
for /f "delims=" %%P in ('"%SystemRoot%\System32\where.exe" $PATH:python.exe 2^>nul') do (
  if not "%%~zP"=="" if not "%%~zP"=="0" (
    "%%P" -I -B -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
    if errorlevel 0 if not errorlevel 1 (
      set "BPP_PYTHON=%%P"
      goto run_python
    )
  )
)

>&2 echo BackupPilot AI: Kein lauffaehiges Python ab Version 3.10 gefunden.
popd
exit /b 1

:run_py
"%BPP_PYTHON%" -3 -B "%~dp0bootstrap.py" %*
set "BPP_RESULT=%ERRORLEVEL%"
goto cleanup

:run_python
"%BPP_PYTHON%" -B "%~dp0bootstrap.py" %*
set "BPP_RESULT=%ERRORLEVEL%"

:cleanup
popd
exit /b %BPP_RESULT%
