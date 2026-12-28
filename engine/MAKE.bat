@echo off
rem Double-click this to make a video.
setlocal
cd /d "%~dp0"
if not exist "v\Scripts\python.exe" (
  echo  Double-click INSTALL.bat first.
  pause
  exit /b 1
)
echo.
echo  Stories:
for %%f in (episodes\*.py) do echo    %%~nf
echo.
set "name=already_home"
set /p "name= Which story? (Enter = already_home) "
echo.
echo    1  Quick look: the whole story as one picture
echo    2  Small moving preview
echo    3  Full size, ready to post
echo.
set "what=2"
set /p "what= 1, 2 or 3? "
set "mode=preview"
if "%what%"=="1" set "mode=sheet"
if "%what%"=="3" set "mode=final"
v\Scripts\python.exe make.py %mode% "%name%"
if errorlevel 1 echo  Something went wrong. Take a picture of this window and send it to Claude.
start "" "%~dp0out"
pause
