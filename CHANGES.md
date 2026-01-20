# CHANGES

## Problem
- The README documented `sort_key` as a two-argument comparator, but the implementation uses it as a single-argument key function. Passing a two-argument lambda raises `TypeError: <lambda>() missing 1 required positional argument`.

## What changed
- Clarified README: `sort_key` is a key function that receives one row list; added examples for numeric-string sorting and for adapting legacy comparators with `functools.cmp_to_key`.
- Added tests in test_sort_key.py covering numeric string sorting, comparator adaptation, mixed numeric types, and handling of empty/None values.
- Added run_tests.bat for one-command execution of the test suite.

## Why
- Align documentation with actual behavior to prevent incorrect comparator usage and the resulting runtime error.
- Guard the corrected guidance with automated tests so regressions or misunderstandings are caught early.

## How to use
- Sort numeric strings (including scientific notation):
  - Set `table.sortby = "one"` and `table.sort_key = lambda row: float(row[0])`.
- Use an existing two-argument comparator:
  - Wrap it with `functools.cmp_to_key`, e.g., `table.sort_key = cmp_to_key(cmp_rows)`.

## Before vs After
- **Before:** README advised passing a two-argument comparator, causing `TypeError` at runtime.
- **After:** README matches the implementation, shows working key-function usage, and includes tests and a one-command runner to verify behavior.
