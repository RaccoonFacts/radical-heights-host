@echo off
setlocal
cd /d "%~dp0"

where dotnet >nul 2>&1
if errorlevel 1 (
    echo The .NET SDK was not found on PATH.
    echo Install the .NET 8 SDK from https://dotnet.microsoft.com/download
    pause
    exit /b 1
)

echo Building...
dotnet build -c Release --nologo -v quiet
if errorlevel 1 (
    echo.
    echo Build failed. See the errors above.
    pause
    exit /b 1
)

echo.
dotnet run -c Release --no-build --nologo -- %*

echo.
echo Server stopped.
pause
