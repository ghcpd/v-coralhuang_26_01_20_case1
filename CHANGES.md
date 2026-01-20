# CHANGES.md - PrettyTable sort_key Parameter Documentation Fix

## Summary

This document describes a **documentation bug** in PrettyTable's README.md regarding the `sort_key` parameter. The actual code implementation is correct; only the documentation was misleading.

---

## What Was the Problem

### The Bug Report

Users attempting to use the `sort_key` parameter following the README documentation would receive a `TypeError`:

```python
import prettytable as pt
table = pt.PrettyTable(["one", "two"])
table.add_row(["1e3", "2e5"])
table.add_row(["201.23", "1.5e3"])
table.add_row(["2.8e5", "13.6"])
table.sortby = "one"
table.sort_key = lambda l1, l2: float(l1[0]) < float(l2[0])  # WRONG!
print(table)
```

**Error:**
```
TypeError: <lambda>() missing 1 required positional argument: 'l2'
```

### Root Cause Analysis

The issue is a **discrepancy between the README documentation and the actual code implementation**:

| Aspect | README.md (Lines 414-421) | prettytable.py (Lines 1006-1012) |
|--------|---------------------------|----------------------------------|
| Function signature | Two arguments (`l1, l2`) | One argument (`row`) |
| Function type | Comparison function | Key function |
| Return value | Negative/positive value for ordering | A comparable value |
| Behavior | Like Python 2's `cmp` parameter | Like Python 3's `key` parameter |

#### README Documentation (INCORRECT):
> *"Pass this a function which accepts two lists of values and returns a negative or positive value depending on whether the first list should appear before or after the second one."*

#### Code Documentation (CORRECT):
> *"sort_key - a function which takes one argument and returns something to be sorted"*

#### Actual Implementation in prettytable.py:
```python
# Line 1955
rows.sort(reverse=options["reversesort"], key=options["sort_key"])
```

The implementation uses Python's standard `list.sort(key=...)` which expects a **key function** (one argument → comparable value), not a **comparison function** (two arguments → ordering indicator).

---

## What Should Be Changed

### Documentation Fix Required

The README.md section about `sort_key` (lines 414-421) should be updated to correctly describe the key function interface.

**Before (INCORRECT):**
```markdown
If you want to specify a custom sorting function, you can use the `sort_key` keyword
argument. Pass this a function which accepts two lists of values and returns a negative
or positive value depending on whether the first list should appear before or after the
second one. If your table has n columns, each list will have n+1 elements. Each list
corresponds to one row of the table. The first element will be whatever data is in the
relevant row, in the column specified by the `sort_by` argument. The remaining n
elements are the data in each of the table's columns, in order, including a repeated
instance of the data in the `sort_by` column.
```

**After (CORRECT):**
```markdown
If you want to specify a custom sorting function, you can use the `sort_key` keyword
argument. Pass this a function which accepts a single list (row) and returns a value
to be used for sorting comparisons. When sorting, each row is "decorated" with the 
sort column value prepended, so if your table has n columns, the list passed to your
function will have n+1 elements:

- Element 0: The value from the column specified by `sortby`
- Elements 1 to n: The data in each of the table's columns, in order

For example, to sort string values as floats:

```python
table.sortby = "one"
table.sort_key = lambda row: float(row[0])  # row[0] is the sortby column value
```

Note: If you prefer using a comparison function (like Python 2's cmp), you can use
`functools.cmp_to_key` to convert it to a key function.
```

---

## Why the Change Was Made

1. **User confusion**: The incorrect documentation leads users to write comparison functions (two arguments) when the code expects key functions (one argument).

2. **Consistency with Python 3**: Python 3 removed the `cmp` parameter from `sort()` and uses `key=` exclusively. The code correctly follows this pattern, but the documentation described the deprecated Python 2 style.

3. **Error prevention**: Correct documentation prevents the `TypeError` that users encounter when following the current README.

---

## How to Use the Corrected Feature

### Basic Usage

The `sort_key` parameter accepts a **key function** - a function that takes a single decorated row and returns a value used for comparison during sorting.

#### Row Structure

When `sortby` is set, each row passed to `sort_key` is "decorated":
```
[sortby_column_value, original_column_1, original_column_2, ..., original_column_n]
```

The first element (`row[0]`) is always the value from the `sortby` column.

### Example 1: Sorting Scientific Notation Strings as Floats

```python
import prettytable as pt

table = pt.PrettyTable(["one", "two"])
table.add_row(["1e3", "2e5"])       # 1e3 = 1000
table.add_row(["201.23", "1.5e3"]) # 201.23 = 201.23
table.add_row(["2.8e5", "13.6"])   # 2.8e5 = 280000

table.sortby = "one"
table.sort_key = lambda row: float(row[0])  # Convert to float for numeric sorting

print(table)
```

**Output:**
```
+--------+--------+
|  one   |  two   |
+--------+--------+
| 201.23 | 1.5e3  |
|  1e3   |  2e5   |
| 2.8e5  |  13.6  |
+--------+--------+
```

### Example 2: Case-Insensitive String Sorting

```python
table = pt.PrettyTable(["Name", "Value"])
table.add_row(["apple", 1])
table.add_row(["Banana", 2])
table.add_row(["CHERRY", 3])

table.sortby = "Name"
table.sort_key = lambda row: row[0].lower()

print(table)
```

### Example 3: Sorting Strings as Integers

```python
table = pt.PrettyTable(["ID", "Name"])
table.add_row(["10", "Ten"])
table.add_row(["2", "Two"])
table.add_row(["100", "Hundred"])

table.sortby = "ID"
table.sort_key = lambda row: int(row[0])  # "2" < "10" < "100" numerically

print(table)
```

### Example 4: Handling None Values

```python
table = pt.PrettyTable(["Name", "Value"])
table.add_row(["Alice", 10])
table.add_row(["Bob", None])
table.add_row(["Charlie", 5])

table.sortby = "Value"
# Sort None values to the end
table.sort_key = lambda row: (row[0] is None, row[0] if row[0] is not None else 0)

print(table)
```

### Example 5: Using with get_string()

```python
table = pt.PrettyTable(["one", "two"])
table.add_row(["1e3", "2e5"])
table.add_row(["201.23", "1.5e3"])
table.add_row(["2.8e5", "13.6"])

# Pass sort_key as parameter to get_string()
output = table.get_string(
    sortby="one",
    sort_key=lambda row: float(row[0])
)
print(output)
```

### Example 6: Using functools.cmp_to_key (Comparison Function Workaround)

If you really prefer comparison-style functions, use `functools.cmp_to_key`:

```python
from functools import cmp_to_key
import prettytable as pt

table = pt.PrettyTable(["one", "two"])
table.add_row(["1e3", "2e5"])
table.add_row(["201.23", "1.5e3"])
table.add_row(["2.8e5", "13.6"])

def compare_as_float(row1, row2):
    """Comparison function: returns -1, 0, or 1."""
    val1, val2 = float(row1[0]), float(row2[0])
    return (val1 > val2) - (val1 < val2)

table.sortby = "one"
table.sort_key = cmp_to_key(compare_as_float)

print(table)
```

---

## Before and After Comparison

### Before (Following README - FAILS)

```python
import prettytable as pt

table = pt.PrettyTable(["one", "two"])
table.add_row(["1e3", "2e5"])
table.add_row(["201.23", "1.5e3"])
table.add_row(["2.8e5", "13.6"])

table.sortby = "one"
# README says: "a function which accepts two lists of values"
table.sort_key = lambda l1, l2: float(l1[0]) < float(l2[0])  # TWO arguments

print(table)  # FAILS with TypeError!
```

**Result:**
```
TypeError: <lambda>() missing 1 required positional argument: 'l2'
```

### After (Correct Usage - WORKS)

```python
import prettytable as pt

table = pt.PrettyTable(["one", "two"])
table.add_row(["1e3", "2e5"])
table.add_row(["201.23", "1.5e3"])
table.add_row(["2.8e5", "13.6"])

table.sortby = "one"
# Correct: a function which accepts ONE row and returns a comparable value
table.sort_key = lambda row: float(row[0])  # ONE argument

print(table)  # Works correctly!
```

**Result:**
```
+--------+--------+
|  one   |  two   |
+--------+--------+
| 201.23 | 1.5e3  |
|  1e3   |  2e5   |
| 2.8e5  |  13.6  |
+--------+--------+
```

---

## Files in This Package

| File | Description |
|------|-------------|
| `prettytable.py` | The PrettyTable library (no code changes needed) |
| `README.md` | Documentation (needs update as described above) |
| `test_sort_key.py` | Comprehensive test suite for sort_key functionality |
| `run_tests.bat` | Windows batch script to run all tests |
| `CHANGES.md` | This documentation file |

---

## Running the Tests

Execute the test suite to verify correct sort_key behavior:

**Windows:**
```cmd
run_tests.bat
```

**Or directly with Python:**
```cmd
python test_sort_key.py
```

The tests verify:
- Basic sort_key functionality
- Scientific notation sorting
- Mixed type handling
- Edge cases (empty tables, None values)
- Correct error when using comparison functions
- Row structure passed to sort_key
- Usage with get_string() method
- functools.cmp_to_key workaround

---

## Conclusion

This is a **documentation-only bug**. The PrettyTable code correctly implements `sort_key` as a key function compatible with Python 3's sorting conventions. The README.md incorrectly describes it as a comparison function (Python 2 style). Users should use a function that takes **one argument** (the decorated row) and returns a **comparable value**.
