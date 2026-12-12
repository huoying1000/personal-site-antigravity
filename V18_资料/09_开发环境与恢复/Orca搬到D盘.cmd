@echo off
setlocal EnableExtensions
title Move Orca to D drive
set "DST=D:\Orca"

echo.
echo  Move Orca and all its files from C: to %DST%
echo  A directory junction is left at each old location, so Orca keeps working.
echo.

rem ---- 1. Orca must not be running ----
tasklist /FI "IMAGENAME eq orca.exe" 2>nul | find /I "orca.exe" >nul
if errorlevel 1 goto :notrunning
echo  Orca is still running (maybe only in the tray, or as a background process).
echo  If Codex is working inside Orca, press N now and wait until it finishes.
choice /C YN /M " Close Orca now"
if errorlevel 2 exit /b 1
taskkill /IM orca.exe /T /F >nul 2>&1
timeout /t 3 /nobreak >nul
tasklist /FI "IMAGENAME eq orca.exe" 2>nul | find /I "orca.exe" >nul
if not errorlevel 1 goto :stillrunning
:notrunning

if not exist "%DST%" mkdir "%DST%"
if not exist "%DST%" goto :nodst

call :move "%LOCALAPPDATA%\Programs\orca"  "%DST%\app"
call :move "%APPDATA%\orca"                "%DST%\appdata-roaming"
call :move "%LOCALAPPDATA%\Orca"           "%DST%\appdata-local"
call :move "%LOCALAPPDATA%\orca-updater"   "%DST%\updater"
call :move "%USERPROFILE%\.orca"           "%DST%\dot-orca"
call :move "%USERPROFILE%\orca"            "%DST%\home-orca"
call :move "%USERPROFILE%\OrcaWork"        "%DST%\OrcaWork"

echo.
echo  ===== RESULT =====
call :report "%LOCALAPPDATA%\Programs\orca"
call :report "%APPDATA%\orca"
call :report "%LOCALAPPDATA%\Orca"
call :report "%LOCALAPPDATA%\orca-updater"
call :report "%USERPROFILE%\.orca"
call :report "%USERPROFILE%\orca"
call :report "%USERPROFILE%\OrcaWork"
echo.
echo  Done. You can open Orca again. Log: %DST%\move-log.txt
pause
exit /b 0

:stillrunning
echo  [STOP] Could not close Orca. Nothing was moved.
pause
exit /b 1

:nodst
echo  [STOP] Cannot create %DST%. Nothing was moved.
pause
exit /b 1

:report
dir /AL "%~dp1" 2>nul | findstr /I /C:" %~nx1 [" >nul
if not errorlevel 1 ( echo  [JUNCTION -^> D] %~1& goto :eof )
if exist "%~1" ( echo  [NOT MOVED]     %~1& goto :eof )
echo  [NOT PRESENT]   %~1
goto :eof

:move
set "SRC=%~1"
set "TGT=%~2"
if not exist "%SRC%" ( echo  [skip] not present: %SRC%& goto :eof )
dir /AL "%~dp1" 2>nul | findstr /I /C:" %~nx1 [" >nul
if not errorlevel 1 ( echo  [skip] already moved: %SRC%& goto :eof )
echo  [copy] %SRC% to %TGT%
robocopy "%SRC%" "%TGT%" /E /COPY:DAT /DCOPY:T /XJ /R:1 /W:1 /NP /NFL /NDL /LOG+:"%DST%\move-log.txt" >nul
if errorlevel 8 ( echo  [FAIL] copy error, original left untouched: %SRC%& goto :eof )
ren "%SRC%" "%~nx1.orca-old" 2>nul
if errorlevel 1 ( echo  [FAIL] folder in use, original left untouched: %SRC%& goto :eof )
mklink /J "%SRC%" "%TGT%" >nul
if errorlevel 1 goto :restore
rd /s /q "%~dp1%~nx1.orca-old"
echo  [ok]   %SRC%
goto :eof
:restore
echo  [FAIL] junction failed, restoring: %SRC%
ren "%~dp1%~nx1.orca-old" "%~nx1"
goto :eof
