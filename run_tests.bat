@echo off
REM ============================================================================
REM PrettyTable sort_key Test Runner
REM ============================================================================
REM This script runs all sort_key related tests for PrettyTable.
REM
REM Usage: run_tests.bat
REM
REM Exit codes:
REM   0 = All tests passed
REM   1 = One or more tests failed
REM ============================================================================

echo.
echo ============================================================================
echo PrettyTable sort_key Parameter Tests
echo ============================================================================
echo.

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0

REM Check if virtual environment exists
if exist "%SCRIPT_DIR%.venv\Scripts\python.exe" (
    set PYTHON_CMD=%SCRIPT_DIR%.venv\Scripts\python.exe
    echo Using virtual environment Python: %PYTHON_CMD%
) else (
    REM Fall back to system Python
    python --version >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Python is not installed or not in PATH.
        echo Please install Python 3.x and try again.
        exit /b 1
    )
    set PYTHON_CMD=python
    echo Using system Python
)

echo.
echo Running tests...
echo.

REM Run the tests
"%PYTHON_CMD%" "%SCRIPT_DIR%test_sort_key.py"

REM Capture the exit code
set EXIT_CODE=%errorlevel%

echo.
if %EXIT_CODE% equ 0 (
    echo ============================================================================
    echo SUCCESS: All tests passed!
    echo ============================================================================
) else (
    echo ============================================================================
    echo FAILURE: Some tests failed. Please review the output above.
    echo ============================================================================
)

exit /b %EXIT_CODE%
