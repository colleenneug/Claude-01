@echo off
rem =========================================================================
rem  Erebus Cradle on Aedan's Playground: double-click to play.
rem
rem  The first time, it builds the game by itself (this takes a while), then
rem  it starts. After that, a double-click just starts the game.
rem
rem    play_erebus.bat          play
rem    play_erebus.bat online   play online (finds a game on your network, or hosts one)
rem    play_erebus.bat server   run an online server with no window (Ctrl+C stops it)
rem    play_erebus.bat update   get the newest version, rebuild, then play
rem =========================================================================
setlocal
cd /d "%~dp0"
set "EXE=build\windows\app\Release\playground_app.exe"

if /i "%~1"=="update" goto update
if not exist "%EXE%" goto firstbuild
goto play

:update
echo Getting the newest version...
git pull
if errorlevel 1 goto pullfailed
call :build
if errorlevel 1 goto failed
goto play

:firstbuild
echo.
echo  The game is not built yet. Building it now.
echo  The first time takes a long while (maybe 20 to 40 minutes).
echo  Leave this window open. The game starts by itself when it is done.
echo.
call :build
if errorlevel 1 goto failed
goto play

:play
if /i "%~1"=="online" (
  "%EXE%" --scene erebus --online
) else if /i "%~1"=="server" (
  "%EXE%" --scene erebus --server
) else (
  "%EXE%" --scene erebus
)
exit /b 0

rem ---------------------------------------------------------------- building
rem Finds Visual Studio's C++ tools (so no special window is needed), then
rem builds the Release game.
:build
if not defined VCPKG_ROOT if exist "C:\vcpkg\vcpkg.exe" set "VCPKG_ROOT=C:\vcpkg"
if not defined VCPKG_ROOT goto novcpkg
set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "%VSWHERE%" goto novs
set "VSDIR="
for /f "usebackq delims=" %%i in (`"%VSWHERE%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VSDIR=%%i"
if not defined VSDIR goto novs
if not exist "%VSDIR%\Common7\Tools\VsDevCmd.bat" goto novs
call "%VSDIR%\Common7\Tools\VsDevCmd.bat" -arch=x64 -no_logo
cmake --preset windows
if errorlevel 1 exit /b 1
cmake --build --preset windows-release
if errorlevel 1 exit /b 1
exit /b 0

:novcpkg
echo.
echo  Could not find vcpkg. It should be in C:\vcpkg (see README.md, "Getting it running on Windows").
exit /b 1

:novs
echo.
echo  Could not find Visual Studio 2022 with C++ ("Desktop development with C++").
echo  Install it from https://visualstudio.microsoft.com/ (the free Community edition is fine).
exit /b 1

:pullfailed
echo.
echo  Could not get the newest version (git pull failed). The game was not changed.
pause
exit /b 1

:failed
echo.
echo  The build did not finish. Copy the red error text above and send it to Claude.
pause
exit /b 1
