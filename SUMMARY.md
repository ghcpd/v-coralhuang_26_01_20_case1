# PrettyTable sort_key Fix - Summary

## Quick Answer

**The issue:** The README documentation was incorrect. The `sort_key` parameter expects a **key function** (1 argument), not a comparator function (2 arguments).

**The fix:** Change from:
```python
table.sort_key = lambda l1, l2: float(l1[0]) < float(l2[0])  # ❌ WRONG
```

To:
```python
table.sort_key = lambda row: float(row[0])  # ✅ CORRECT
```

## Files Included

### 1. **CHANGES.md** (Complete Documentation)
- Root cause analysis
- Before/after comparison
- Complete usage guide with 8+ examples
- Technical implementation details
- Migration guide for affected users

### 2. **test_sort_key.py** (Comprehensive Tests)
- 17 test cases covering:
  - Scientific notation, strings, integers
  - Edge cases (None values, empty tables, single rows)
  - Complex scenarios (negative numbers, custom logic)
  - Error handling
- All tests pass ✓

### 3. **run_tests.bat** (One-Command Testing)
- Windows batch script for easy testing
- Clear pass/fail output
- Proper exit codes for CI/CD

### 4. **demo_sort_key.py** (Interactive Demo)
- Shows the incorrect usage and error
- Shows the correct usage
- Includes 4+ practical examples

## Running the Demo

```bash
# See the problem and solution
python demo_sort_key.py

# Run all tests
run_tests.bat  # Windows
python test_sort_key.py  # Any platform
```

## The Problem Explained

The README stated (incorrectly):
> Pass this a function which accepts **two lists** of values and returns a negative
> or positive value...

But the actual implementation uses Python's `list.sort(key=...)`, which requires:
> A function that accepts **one argument** and returns a comparable value

## Common Use Cases

```python
# Scientific notation
table.sort_key = lambda row: float(row[0])

# Case-insensitive
table.sort_key = lambda row: row[0].lower()

# String to integer
table.sort_key = lambda row: int(row[0])

# By length
table.sort_key = lambda row: len(row[0])

# Absolute value
table.sort_key = lambda row: abs(row[0])

# Multi-level (length, then alphabetically)
table.sort_key = lambda row: (len(row[0]), row[0])
```

## Key Points

1. ✅ **One argument** - `sort_key` takes one row
2. ✅ **row[0]** - The decorated row has the sort column at index 0
3. ✅ **Return comparable** - Return int, float, str, tuple, etc.
4. ❌ **Not a comparator** - Don't return boolean or use 2 arguments
5. ✅ **Standard Python** - Works like `list.sort(key=...)`

## Test Results

```
Ran 17 tests in 0.017s

OK - All tests passed! ✓
```

## What Was Changed

**Code:** No changes needed - implementation was correct

**Documentation:** README needs updating (see CHANGES.md for recommended text)

**Tests:** Added comprehensive test suite to prevent future confusion

## For More Information

See [CHANGES.md](CHANGES.md) for:
- Detailed technical analysis
- Complete migration guide
- All use case examples
- Implementation details
- Recommendations for maintainers
