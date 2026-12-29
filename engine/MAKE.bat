@echo off
rem Double-click this to look at a film, test it or film it.
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
if not exist "v\Scripts\python.exe" (
  echo  Double-click INSTALL.bat first.
  pause
  exit /b 1
)
v\Scripts\python.exe menu.py
pause
