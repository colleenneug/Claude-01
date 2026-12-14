@echo off
rem Erebus Cradle on Aedan's Playground: double-click to play.
rem   play_erebus.bat          play
rem   play_erebus.bat online   play online (finds a game on your network, or hosts one)
rem   play_erebus.bat server   run a dedicated online server (Ctrl+C stops it)
setlocal
cd /d "%~dp0"
set EXE=build\windows\app\Release\playground_app.exe
if not exist "%EXE%" set EXE=build\windows\app\Debug\playground_app.exe
if not exist "%EXE%" (
  echo The game is not built yet. In a "Developer PowerShell for VS 2022", from this folder, run:
  echo   cmake --preset windows
  echo   cmake --build --preset windows-release
  pause
  exit /b 1
)
if /i "%1"=="online" (
  "%EXE%" --scene erebus --online
) else if /i "%1"=="server" (
  "%EXE%" --scene erebus --server
) else (
  "%EXE%" --scene erebus
)
