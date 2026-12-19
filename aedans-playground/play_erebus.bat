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
rem Any Visual Studio with C++ works (2019, 2022, 2026): it builds with Ninja.
set "EXE=build\windows-ninja\app\playground_app.exe"
if not exist "%EXE%" if exist "build\windows\app\Release\playground_app.exe" set "EXE=build\windows\app\Release\playground_app.exe"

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
echo Using Visual Studio in %VSDIR%
call "%VSDIR%\Common7\Tools\VsDevCmd.bat" -arch=x64 -host_arch=x64 -no_logo
rem Visual Studio 2019's own CMake is too old for this project's presets
rem (3.24 or newer is needed): a CMake installed from cmake.org goes first.
if exist "%ProgramFiles%\CMake\bin\cmake.exe" set "PATH=%ProgramFiles%\CMake\bin;%PATH%"
cmake --preset windows-ninja
if errorlevel 1 exit /b 1
cmake --build --preset windows-ninja
if errorlevel 1 exit /b 1
set "EXE=build\windows-ninja\app\playground_app.exe"
exit /b 0

:novcpkg
echo.
echo  Could not find vcpkg. It should be in C:\vcpkg (see README.md, "Getting it running on Windows").
exit /b 1

:novs
echo.
echo  Could not find Visual Studio with C++ ("Desktop development with C++").
echo  Any version works (2019, 2022 or 2026). Get the free Community edition from
echo  https://visualstudio.microsoft.com/ and tick "Desktop development with C++".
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
