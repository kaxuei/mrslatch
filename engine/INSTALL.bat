@echo off
rem Double-click this once. Everything goes into this folder, nothing else on your PC changes.
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "UV_INSTALL_DIR=%~dp0tools"
set "UV_PYTHON_INSTALL_DIR=%~dp0tools\python"
set "UV_CACHE_DIR=%~dp0tools\cache"
set "UV_NO_MODIFY_PATH=1"
echo.
echo  1 of 4  Getting the installer
if not exist "tools\uv.exe" powershell -NoProfile -ExecutionPolicy ByPass -Command "irm https://astral.sh/uv/install.ps1 | iex"
if not exist "tools\uv.exe" goto bad
echo.
echo  2 of 4  Getting Python and Blender (about 600 MB)
if not exist "v\Scripts\python.exe" tools\uv.exe venv --python 3.13 v || goto bad
tools\uv.exe pip install --python v\Scripts\python.exe -r requirements.txt || goto bad
echo.
echo  3 of 4  Testing that everything works here (a few minutes)
v\Scripts\python.exe tests\run_all.py quick || goto bad
echo.
echo  4 of 4  Finding the fastest way to film on this computer (three to six minutes)
v\Scripts\python.exe tune.py || goto bad
echo.
echo  Ready. Double-click MAKE.bat to look at a film or to film it.
pause
exit /b 0
:bad
echo.
echo  Something went wrong. Copy the lines above, or take a picture of this window, and send it to whoever helps you.
pause
exit /b 1
