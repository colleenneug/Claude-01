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
rem    play_erebus.bat low      play with low graphics (faster, no glow or dust)
rem
rem  Visual Studio 2022 or 2026 with C++ (2019 is too old): CMake picks the
rem  newest one installed.
rem =========================================================================
setlocal
cd /d "%~dp0"
set "BASELINE=8f363bdc11359ede4bc51e5eb32a2617538049c8"
call :findexe

if /i "%~1"=="update" goto update
if not defined EXE goto firstbuild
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
call :findexe
if not defined EXE goto failed
if /i "%~1"=="online" (
  "%EXE%" --scene erebus --online
) else if /i "%~1"=="low" (
  "%EXE%" --scene erebus --quality low
) else if /i "%~1"=="server" (
  "%EXE%" --scene erebus --server
) else (
  "%EXE%" --scene erebus
)
exit /b 0

rem The game, wherever a build put it (newest way first).
:findexe
set "EXE="
if exist "build\windows-vs\app\Release\playground_app.exe" set "EXE=build\windows-vs\app\Release\playground_app.exe"
if defined EXE exit /b 0
if exist "build\windows-ninja\app\playground_app.exe" set "EXE=build\windows-ninja\app\playground_app.exe"
if defined EXE exit /b 0
if exist "build\windows\app\Release\playground_app.exe" set "EXE=build\windows\app\Release\playground_app.exe"
exit /b 0

rem ---------------------------------------------------------------- building
:build
if not defined VCPKG_ROOT if exist "C:\vcpkg\bootstrap-vcpkg.bat" set "VCPKG_ROOT=C:\vcpkg"
if not defined VCPKG_ROOT goto novcpkg
set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "%VSWHERE%" goto novs
set "VSDIR="
rem 2022 (version 17) or newer: 2019's compiler is too old for this code (std::format).
for /f "usebackq delims=" %%i in (`"%VSWHERE%" -latest -products * -version [17.0^,^) -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VSDIR=%%i"
if not defined VSDIR goto novs
echo Using Visual Studio in %VSDIR%
rem A CMake from cmake.org goes first (Visual Studio 2019's own is too old).
if exist "%ProgramFiles%\CMake\bin\cmake.exe" set "PATH=%ProgramFiles%\CMake\bin;%PATH%"

rem vcpkg has to know the package versions this project was made with: an
rem older vcpkg folder is brought up to date (once).
git -C "%VCPKG_ROOT%" cat-file -e %BASELINE% >nul 2>&1
if not errorlevel 1 goto vcpkgready
echo Updating vcpkg in %VCPKG_ROOT% (it is older than this project)...
git -C "%VCPKG_ROOT%" pull --ff-only
if errorlevel 1 git -C "%VCPKG_ROOT%" fetch origin
call "%VCPKG_ROOT%\bootstrap-vcpkg.bat" -disableMetrics
:vcpkgready

rem The Vulkan SDK's shader compiler (glslc). Found even when the SDK was
rem installed after this window was opened (VULKAN_SDK not set here yet).
if defined VULKAN_SDK if not exist "%VULKAN_SDK%\Bin\glslc.exe" set "VULKAN_SDK="
if not defined VULKAN_SDK for /d %%d in ("C:\VulkanSDK\*") do if exist "%%d\Bin\glslc.exe" set "VULKAN_SDK=%%d"
if not defined VULKAN_SDK goto novulkan
echo Using the Vulkan SDK in %VULKAN_SDK%
set "PATH=%VULKAN_SDK%\Bin;%PATH%"

cmake -S . -B build\windows-vs -A x64 -DCMAKE_TOOLCHAIN_FILE="%VCPKG_ROOT%\scripts\buildsystems\vcpkg.cmake" -DPLAYGROUND_WARNINGS_AS_ERRORS=OFF
if not errorlevel 1 goto configured
rem The build folder remembers the Visual Studio it was first set up with;
rem if that one has moved or gone (an update, a reinstall), start it afresh.
echo.
echo  Setting up the build folder again (Visual Studio has changed since last time)...
if exist "build\windows-vs\CMakeCache.txt" del /q "build\windows-vs\CMakeCache.txt"
if exist "build\windows-vs\CMakeFiles" rmdir /s /q "build\windows-vs\CMakeFiles"
cmake -S . -B build\windows-vs -A x64 -DCMAKE_TOOLCHAIN_FILE="%VCPKG_ROOT%\scripts\buildsystems\vcpkg.cmake" -DPLAYGROUND_WARNINGS_AS_ERRORS=OFF
if errorlevel 1 exit /b 1
:configured
cmake --build build\windows-vs --config Release --parallel --target playground_app
if errorlevel 1 exit /b 1
exit /b 0

:novcpkg
echo.
echo  Could not find vcpkg. It should be in C:\vcpkg (see README.md, "Getting it running on Windows").
exit /b 1

:novulkan
echo.
echo  The Vulkan SDK is missing (the game needs its shader compiler, glslc).
echo  1. Go to https://vulkan.lunarg.com/sdk/home and click the Windows installer.
echo  2. Run it and keep the default options (Next, Next, Install).
echo  3. Run play_erebus.bat again.
exit /b 1

:novs
echo.
echo  Could not find Visual Studio 2022 or newer with C++ ("Desktop development with C++").
echo  (Visual Studio 2019 is too old for this game.) Open the Visual Studio Installer:
echo  repair Visual Studio 2026 or 2022 if it is listed, or install the free Community
echo  edition from https://visualstudio.microsoft.com/ and tick "Desktop development with C++".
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
