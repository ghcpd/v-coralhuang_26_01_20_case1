import math
import unittest

import prettytable as pt


class SortKeyTests(unittest.TestCase):
    def _get_sorted_rows(self, table: pt.PrettyTable):
        """
        White-box helper: PrettyTable exposes sorted output via get_string/HTML/etc.
        For deterministic assertions, we rely on `_get_options` + `_get_rows`, which
        applies the same sorting logic used for rendering. This avoids brittle string
        parsing and keeps tests focused on sort order semantics.
        """

        options = table._get_options({})  # type: ignore[attr-defined]
        return table._get_rows(options)  # type: ignore[attr-defined]

    def test_sort_key_receives_single_decorated_row(self):
        table = pt.PrettyTable(["one", "two"])
        table.add_row(["1e3", "2e5"])
        table.add_row(["201.23", "1.5e3"])
        table.sortby = "one"

        calls = []

        def key(row):
            calls.append(row)
            return float(row[0])

        table.sort_key = key
        _ = self._get_sorted_rows(table)

        self.assertGreater(len(calls), 0, "sort_key should be invoked at least once")
        first = calls[0]
        # Decorated row: [sortby_value] + original row
        self.assertEqual(len(first), len(table.field_names) + 1)
        self.assertEqual(first[0], first[1])  # sortby column duplicated at index 1

    def test_sort_key_numeric_strings_and_scientific_notation(self):
        table = pt.PrettyTable(["one", "two"])
        table.add_row(["1e3", "2e5"])
        table.add_row(["201.23", "1.5e3"])
        table.add_row(["2.8e5", "13.6"])
        table.sortby = "one"
        table.sort_key = lambda row: float(row[0])

        rows = self._get_sorted_rows(table)
        self.assertEqual(
            [r[0] for r in rows],
            ["201.23", "1e3", "2.8e5"],
        )

    def test_sort_key_mixed_numeric_types(self):
        table = pt.PrettyTable(["val"])
        table.add_rows([
            [10],
            ["4"],
            [3.14],
            ["2e2"],
        ])
        table.sortby = "val"

        def to_float(v):
            if isinstance(v, (int, float)):
                return float(v)
            return float(v)

        table.sort_key = lambda row: to_float(row[0])
        rows = self._get_sorted_rows(table)
        self.assertEqual([r[0] for r in rows], [3.14, "4", 10, "2e2"])

    def test_sort_key_none_and_empty_values(self):
        table = pt.PrettyTable(["val", "note"])
        table.add_rows(
            [
                [None, "none"],
                ["", "empty"],
                ["5", "five"],
                [0, "zero"],
            ]
        )
        table.sortby = "val"

        def safe_key(row):
            v = row[0]
            # Sort None last, empty string first, then numeric order
            if v is None:
                return (1, math.inf)
            if v == "":
                return (0, -math.inf)
            try:
                return (0, float(v))
            except (TypeError, ValueError):
                return (0, str(v))

        table.sort_key = safe_key
        rows = self._get_sorted_rows(table)
        self.assertEqual([r[1] for r in rows], ["empty", "zero", "five", "none"])

    def test_sort_key_override_per_call(self):
        table = pt.PrettyTable(["val"])
        table.add_rows([[1], [2], [3]])
        table.sortby = "val"
        table.sort_key = lambda row: row[0]  # identity

        # Override to sort descending via per-call key
        out_rows = table._get_rows(  # type: ignore[attr-defined]
            table._get_options({"sort_key": lambda row: -row[0]})  # type: ignore[attr-defined]
        )
        self.assertEqual([r[0] for r in out_rows], [3, 2, 1])

    def test_sort_key_not_used_when_sortby_is_none(self):
        table = pt.PrettyTable(["val"])
        table.add_rows([[1], [2]])
        table.sortby = None

        def key(_):
            raise AssertionError("sort_key should not be called when sortby is None")

        table.sort_key = key
        rows = self._get_sorted_rows(table)
        self.assertEqual([r[0] for r in rows], [1, 2])


if __name__ == "__main__":
    unittest.main()
