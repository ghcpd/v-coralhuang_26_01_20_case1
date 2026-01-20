import unittest
from functools import cmp_to_key

from prettytable import PrettyTable


def _sorted_rows(table: PrettyTable, **kwargs):
    """Return rows after PrettyTable's sorting/filtering pipeline."""
    options = table._get_options(kwargs)
    return table._get_rows(options)


class SortKeyTests(unittest.TestCase):
    def test_numeric_strings_sorted_as_floats(self):
        table = PrettyTable(["one", "two"])
        table.add_row(["1e3", "2e5"])
        table.add_row(["201.23", "1.5e3"])
        table.add_row(["2.8e5", "13.6"])

        rows = _sorted_rows(table, sortby="one", sort_key=lambda row: float(row[0]))

        self.assertEqual([r[0] for r in rows], ["201.23", "1e3", "2.8e5"])

    def test_cmp_to_key_supports_two_arg_comparator(self):
        table = PrettyTable(["value", "label"])
        table.add_row(["10", "first"])
        table.add_row(["2", "second"])
        table.add_row(["30", "third"])

        def comparator(left, right):
            return (float(left[0]) > float(right[0])) - (float(left[0]) < float(right[0]))

        rows = _sorted_rows(table, sortby="value", sort_key=cmp_to_key(comparator))

        self.assertEqual([r[1] for r in rows], ["second", "first", "third"])

    def test_mixed_numeric_types_sort_correctly(self):
        table = PrettyTable(["value", "label"])
        table.add_row([5, "int"])
        table.add_row(["2", "str"])
        table.add_row([7.5, "float"])
        table.add_row([3, "int-two"])

        rows = _sorted_rows(table, sortby="value", sort_key=lambda row: float(row[0]))

        self.assertEqual([r[0] for r in rows], ["2", 3, 5, 7.5])

    def test_none_and_empty_are_sorted_last(self):
        table = PrettyTable(["value", "label"])
        table.add_row(["5", "five"])
        table.add_row([None, "none"])
        table.add_row(["", "empty"])
        table.add_row(["3", "three"])

        def none_safe_key(row):
            value = row[0]
            is_missing = value in (None, "")
            numeric = float(value) if not is_missing else float("inf")
            return (is_missing, numeric)

        rows = _sorted_rows(table, sortby="value", sort_key=none_safe_key)

        ordered = [r[0] for r in rows]
        self.assertEqual(ordered[:2], ["3", "5"])
        self.assertCountEqual(ordered[2:], ["", None])


if __name__ == "__main__":
    unittest.main()
