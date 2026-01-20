@echo off
REM ============================================================================
REM PrettyTable sort_key Test Runner
REM ============================================================================
REM This script runs all tests for the sort_key parameter functionality.
REM It provides clear output and appropriate exit codes for CI/CD integration.
REM ============================================================================

echo.
echo ============================================================================
echo Running PrettyTable sort_key Tests
echo ============================================================================
echo.

REM Run the test suite
python test_sort_key.py

REM Capture the exit code
set TEST_EXIT_CODE=%ERRORLEVEL%

echo.
echo ============================================================================
if %TEST_EXIT_CODE% EQU 0 (
    echo [SUCCESS] All tests passed!
    echo ============================================================================
) else (
    echo [FAILURE] Some tests failed. Please review the output above.
    echo ============================================================================
)
echo.

REM Exit with the test exit code
exit /b %TEST_EXIT_CODE%
