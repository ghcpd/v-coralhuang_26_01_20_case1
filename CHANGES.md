# CHANGES

## 🐞 Summary of the Issue

- **What was wrong?** The README incorrectly documented `sort_key` as a *comparator* that
  accepts **two lists** and returns a negative/positive value.
- **What actually happens?** The library implementation (authoritative `prettytable.py`)
  expects `sort_key` to be a **key function** taking **one decorated row** (like
  `sorted(..., key=...)`).
- **Symptom observed:** Using a 2-argument lambda (e.g., `lambda l1, l2: ...`) causes a
  `TypeError: <lambda>() missing 1 required positional argument: 'l2'` because the sort
  machinery calls the function with a single argument.

## 🔍 Root Cause Analysis

| Aspect              | README (before)                                         | Implementation (`prettytable.py`)                             |
|---------------------|----------------------------------------------------------|----------------------------------------------------------------|
| Function signature  | Comparator: `func(list_a, list_b) -> int`                | Key function: `func(row) -> sortable_value`                    |
| Row structure       | Described as two lists of length `n+1`                   | Actual row passed is **one** list: `[row[sortindex]] + row`    |
| Sorting mechanism   | Implied `cmp`-style comparison                          | Uses `list.sort(key=options["sort_key"], reverse=...)`         |
| Type hints          | Not discussed                                           | `Callable[[RowType], SupportsRichComparison]`                  |

The library code is correct and authoritative; the README was inconsistent with the
actual behavior.

## ✅ What Changed

- **Documentation fix:** Updated `README.md` to correctly describe `sort_key` as a
  single-argument key function that receives a *decorated row* (`[row[sortindex]] + row`).
  Added a working example for sorting numeric strings (including scientific notation).
- **Tests added:** New `test_sort_key.py` with comprehensive coverage:
  - Verifies `sort_key` receives exactly one decorated row.
  - Sorting numeric strings/scientific notation via `float(row[0])`.
  - Mixed numeric types (int/float/str) coercion.
  - Handling of `None` and empty strings with custom tuple keys.
  - Per-call override of `sort_key` via `get_options` (white-box) and ensuring
    `sort_key` is not invoked when `sortby` is `None`.
- **One-command test runner:** Added `run_tests.bat` to execute all tests with stdlib
  `unittest` and return appropriate exit codes.

## 💡 How to Use `sort_key` Correctly

```python
from prettytable import PrettyTable

table = PrettyTable(["one", "two"])
table.add_row(["1e3", "2e5"])
table.add_row(["201.23", "1.5e3"])
table.add_row(["2.8e5", "13.6"])

table.sortby = "one"
# sort_key receives ONE decorated row: [sortby_value, *original_row]
table.sort_key = lambda row: float(row[0])  # row[0] is the sortby column value

print(table)
```

> 🔧 Tip: For `None`/mixed types, return a tuple such as `(row[0] is None, convert(row[0]))`
> so `None` sorts last and values are coerced safely.

## 🔄 Before vs After

|                      | Before (docs)                                          | After (docs + tests)                                               |
|----------------------|--------------------------------------------------------|--------------------------------------------------------------------|
| `sort_key` signature | `lambda l1, l2: ...` (cmp-style, 2 args)               | `lambda row: ...` (key-style, 1 arg)                              |
| Behavior             | TypeError: missing positional argument `l2`            | Sorts as expected (e.g., scientific notation via `float(row[0])`) |
| Guidance             | Comparator semantics, `n+1` elements per list         | Decorated-row key semantics, with practical examples & tips       |
| Tests                | None                                                   | `test_sort_key.py` covers core and edge cases                     |
| One-command tests    | None                                                   | `run_tests.bat` (Windows)                                         |

## 📁 Files Added/Updated

- **Updated** `README.md` – corrected `sort_key` documentation and example
- **Added** `test_sort_key.py` – comprehensive unit tests for `sort_key`
- **Added** `run_tests.bat` – run `python -m unittest -v` with clear pass/fail output
- **Added** `CHANGES.md` – this document

## 🔬 Running the Tests

```bat
run_tests.bat
```

- Returns **0** on success, non-zero on failure
- Uses stdlib `unittest` (no extra dependencies required)

## 📎 Notes

- No changes were made to `prettytable.py`; it remains the authoritative implementation.
- The documentation now aligns with the actual implementation and type hints in
  `prettytable.py`.
