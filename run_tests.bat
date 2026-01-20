@echo off
setlocal enableextensions

REM Run all tests with the stdlib unittest discovery
python -m unittest -v
set EXITCODE=%ERRORLEVEL%

if %EXITCODE%==0 (
    echo ✅ All tests passed.
) else (
    echo ❌ Tests failed with exit code %EXITCODE%.
)

exit /b %EXITCODE%
