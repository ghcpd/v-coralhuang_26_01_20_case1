#!/usr/bin/env python
"""
Comprehensive test suite for PrettyTable sort_key functionality.

This test suite verifies the correct behavior of the sort_key parameter,
which is a KEY FUNCTION (not a comparison function) that takes a single
row argument and returns a value used for sorting.
"""

import sys
import unittest
from functools import cmp_to_key

# Import the local prettytable module
import prettytable as pt


class TestSortKeyBasicFunctionality(unittest.TestCase):
    """Test basic sort_key functionality with simple data types."""

    def setUp(self):
        """Set up a basic table for testing."""
        self.table = pt.PrettyTable(["Name", "Value"])
        self.table.add_row(["Charlie", 30])
        self.table.add_row(["Alice", 10])
        self.table.add_row(["Bob", 20])

    def test_default_sorting_without_sort_key(self):
        """Test that default sorting works (alphabetical for strings)."""
        self.table.sortby = "Name"
        output = self.table.get_string()
        lines = output.strip().split('\n')
        # Extract data rows (skip header and borders)
        data_lines = [line for line in lines if '|' in line and 'Name' not in line]
        self.assertIn('Alice', data_lines[0])
        self.assertIn('Bob', data_lines[1])
        self.assertIn('Charlie', data_lines[2])

    def test_sort_key_with_numeric_column(self):
        """Test sort_key works with numeric values."""
        self.table.sortby = "Value"
        self.table.sort_key = lambda row: row[0]  # First element is the sort column value
        output = self.table.get_string()
        lines = output.strip().split('\n')
        data_lines = [line for line in lines if '|' in line and 'Name' not in line]
        self.assertIn('10', data_lines[0])
        self.assertIn('20', data_lines[1])
        self.assertIn('30', data_lines[2])

    def test_sort_key_reverse_order(self):
        """Test sort_key with reverse sorting."""
        self.table.sortby = "Value"
        self.table.sort_key = lambda row: row[0]
        self.table.reversesort = True
        output = self.table.get_string()
        lines = output.strip().split('\n')
        data_lines = [line for line in lines if '|' in line and 'Name' not in line]
        self.assertIn('30', data_lines[0])
        self.assertIn('20', data_lines[1])
        self.assertIn('10', data_lines[2])


class TestSortKeyScientificNotation(unittest.TestCase):
    """Test sort_key with scientific notation strings (the original bug report scenario)."""

    def setUp(self):
        """Set up table with scientific notation values."""
        self.table = pt.PrettyTable(["one", "two"])
        self.table.add_row(["1e3", "2e5"])       # 1000
        self.table.add_row(["201.23", "1.5e3"])  # 201.23
        self.table.add_row(["2.8e5", "13.6"])    # 280000

    def test_correct_sort_key_implementation(self):
        """
        Test the CORRECT way to use sort_key.
        
        The key function takes a single decorated row where:
        - row[0] = the value from the sortby column
        - row[1:] = the full original row
        
        The function should return a value that can be compared for sorting.
        """
        self.table.sortby = "one"
        # CORRECT: Key function takes ONE argument and returns a comparable value
        self.table.sort_key = lambda row: float(row[0])
        
        output = self.table.get_string()
        lines = output.strip().split('\n')
        data_lines = [line for line in lines if '|' in line and 'one' not in line]
        
        # Expected order: 201.23 < 1e3 (1000) < 2.8e5 (280000)
        self.assertIn('201.23', data_lines[0])
        self.assertIn('1e3', data_lines[1])
        self.assertIn('2.8e5', data_lines[2])

    def test_sort_key_scientific_notation_descending(self):
        """Test sorting scientific notation in descending order."""
        self.table.sortby = "one"
        self.table.sort_key = lambda row: float(row[0])
        self.table.reversesort = True
        
        output = self.table.get_string()
        lines = output.strip().split('\n')
        data_lines = [line for line in lines if '|' in line and 'one' not in line]
        
        # Expected order: 2.8e5 (280000) > 1e3 (1000) > 201.23
        self.assertIn('2.8e5', data_lines[0])
        self.assertIn('1e3', data_lines[1])
        self.assertIn('201.23', data_lines[2])

    def test_incorrect_comparison_function_raises_error(self):
        """
        Verify that using a comparison function (wrong approach) raises TypeError.
        
        This is what the user originally tried - a function with TWO arguments
        comparing values, which is NOT how sort_key works.
        """
        self.table.sortby = "one"
        # WRONG: This is a comparison function, not a key function
        self.table.sort_key = lambda l1, l2: float(l1[0]) < float(l2[0])
        
        with self.assertRaises(TypeError):
            self.table.get_string()


class TestSortKeyWithMixedTypes(unittest.TestCase):
    """Test sort_key behavior with mixed data types."""

    def test_string_to_int_conversion(self):
        """Test sorting strings as integers."""
        table = pt.PrettyTable(["ID", "Name"])
        table.add_row(["10", "Ten"])
        table.add_row(["2", "Two"])
        table.add_row(["100", "Hundred"])
        
        table.sortby = "ID"
        # Without sort_key, "10" < "100" < "2" (string comparison)
        # With sort_key converting to int: 2 < 10 < 100
        table.sort_key = lambda row: int(row[0])
        
        output = table.get_string()
        lines = output.strip().split('\n')
        data_lines = [line for line in lines if '|' in line and 'ID' not in line]
        
        self.assertIn('Two', data_lines[0])
        self.assertIn('Ten', data_lines[1])
        self.assertIn('Hundred', data_lines[2])

    def test_case_insensitive_string_sorting(self):
        """Test case-insensitive sorting using sort_key."""
        table = pt.PrettyTable(["Name", "Value"])
        table.add_row(["apple", 1])
        table.add_row(["Banana", 2])
        table.add_row(["CHERRY", 3])
        
        table.sortby = "Name"
        table.sort_key = lambda row: row[0].lower()
        
        output = table.get_string()
        lines = output.strip().split('\n')
        data_lines = [line for line in lines if '|' in line and 'Name' not in line]
        
        self.assertIn('apple', data_lines[0])
        self.assertIn('Banana', data_lines[1])
        self.assertIn('CHERRY', data_lines[2])


class TestSortKeyEdgeCases(unittest.TestCase):
    """Test edge cases for sort_key functionality."""

    def test_empty_table(self):
        """Test that sort_key doesn't break on empty table."""
        table = pt.PrettyTable(["A", "B"])
        table.sortby = "A"
        table.sort_key = lambda row: row[0]
        # Should not raise an error
        output = table.get_string()
        self.assertIsInstance(output, str)

    def test_single_row_table(self):
        """Test sort_key with only one row."""
        table = pt.PrettyTable(["A", "B"])
        table.add_row([1, 2])
        table.sortby = "A"
        table.sort_key = lambda row: row[0]
        output = table.get_string()
        self.assertIn('1', output)

    def test_sort_key_with_none_values_using_custom_handler(self):
        """Test handling None values with a custom sort_key."""
        table = pt.PrettyTable(["Name", "Value"])
        table.add_row(["Alice", 10])
        table.add_row(["Bob", None])
        table.add_row(["Charlie", 5])
        
        table.sortby = "Value"
        # Handle None by treating it as a very large value (sorts to end)
        table.sort_key = lambda row: (row[0] is None, row[0] if row[0] is not None else 0)
        
        output = table.get_string()
        lines = output.strip().split('\n')
        data_lines = [line for line in lines if '|' in line and 'Name' not in line]
        
        # Charlie (5) should be first, Alice (10) second, Bob (None) last
        self.assertIn('Charlie', data_lines[0])
        self.assertIn('Alice', data_lines[1])
        self.assertIn('Bob', data_lines[2])

    def test_sort_key_with_complex_objects(self):
        """Test sort_key with tuple values."""
        table = pt.PrettyTable(["Data", "Info"])
        table.add_row([(3, 1), "First"])
        table.add_row([(1, 2), "Second"])
        table.add_row([(2, 3), "Third"])
        
        table.sortby = "Data"
        table.sort_key = lambda row: row[0][0]  # Sort by first element of tuple
        
        output = table.get_string()
        lines = output.strip().split('\n')
        data_lines = [line for line in lines if '|' in line and 'Data' not in line]
        
        self.assertIn('Second', data_lines[0])
        self.assertIn('Third', data_lines[1])
        self.assertIn('First', data_lines[2])


class TestSortKeyWithGetString(unittest.TestCase):
    """Test sort_key when passed to get_string() method."""

    def test_sort_key_as_get_string_parameter(self):
        """Test passing sort_key to get_string() instead of setting as attribute."""
        table = pt.PrettyTable(["one", "two"])
        table.add_row(["1e3", "2e5"])
        table.add_row(["201.23", "1.5e3"])
        table.add_row(["2.8e5", "13.6"])
        
        # Pass sort_key directly to get_string
        output = table.get_string(
            sortby="one",
            sort_key=lambda row: float(row[0])
        )
        
        lines = output.strip().split('\n')
        data_lines = [line for line in lines if '|' in line and 'one' not in line]
        
        self.assertIn('201.23', data_lines[0])
        self.assertIn('1e3', data_lines[1])
        self.assertIn('2.8e5', data_lines[2])


class TestCmpToKeyWorkaround(unittest.TestCase):
    """
    Test using functools.cmp_to_key as a workaround for comparison functions.
    
    If users really want to use comparison-style functions, they can use
    functools.cmp_to_key to convert them to key functions.
    """

    def test_cmp_to_key_workaround(self):
        """
        Demonstrate using cmp_to_key for comparison-style sorting.
        
        This shows how to convert a comparison function to a key function
        if someone really prefers that style.
        """
        table = pt.PrettyTable(["one", "two"])
        table.add_row(["1e3", "2e5"])
        table.add_row(["201.23", "1.5e3"])
        table.add_row(["2.8e5", "13.6"])
        
        def compare_as_float(row1, row2):
            """Comparison function: negative if row1 < row2, positive if row1 > row2."""
            val1 = float(row1[0])
            val2 = float(row2[0])
            return (val1 > val2) - (val1 < val2)
        
        table.sortby = "one"
        table.sort_key = cmp_to_key(compare_as_float)
        
        output = table.get_string()
        lines = output.strip().split('\n')
        data_lines = [line for line in lines if '|' in line and 'one' not in line]
        
        self.assertIn('201.23', data_lines[0])
        self.assertIn('1e3', data_lines[1])
        self.assertIn('2.8e5', data_lines[2])


class TestDocumentedBehaviorVsActualBehavior(unittest.TestCase):
    """
    Tests verifying the difference between README documentation and actual behavior.
    
    README (INCORRECT) says:
    "Pass this a function which accepts two lists of values and returns a negative
    or positive value depending on whether the first list should appear before or
    after the second one."
    
    Code (CORRECT) says:
    "sort_key - a function which takes one argument and returns something to be sorted"
    """

    def test_actual_behavior_uses_key_function(self):
        """Verify that the actual implementation uses a key function (1 argument)."""
        table = pt.PrettyTable(["Value"])
        table.add_row(["3"])
        table.add_row(["1"])
        table.add_row(["2"])
        
        call_counts = {"single_arg": 0, "double_arg": 0}
        
        def key_func(row):
            call_counts["single_arg"] += 1
            return int(row[0])
        
        table.sortby = "Value"
        table.sort_key = key_func
        table.get_string()
        
        # The key function should have been called (at least once per row)
        self.assertGreater(call_counts["single_arg"], 0)

    def test_row_structure_in_sort_key(self):
        """
        Verify the structure of the row passed to sort_key.
        
        When sortby is set, rows are "decorated" with the sort column value prepended:
        [sort_column_value, original_col1, original_col2, ...]
        """
        table = pt.PrettyTable(["A", "B", "C"])
        table.add_row([1, 2, 3])
        
        captured_rows = []
        
        def capture_row(row):
            captured_rows.append(row[:])  # Make a copy
            return row[0]
        
        table.sortby = "B"
        table.sort_key = capture_row
        table.get_string()
        
        # The row should be [B_value, A_value, B_value, C_value]
        # i.e., [2, 1, 2, 3]
        self.assertEqual(len(captured_rows), 1)
        self.assertEqual(captured_rows[0][0], 2)  # B value (decorated)
        self.assertEqual(captured_rows[0][1], 1)  # A value
        self.assertEqual(captured_rows[0][2], 2)  # B value (original)
        self.assertEqual(captured_rows[0][3], 3)  # C value


def run_tests():
    """Run all tests and return results."""
    # Create a test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestSortKeyBasicFunctionality))
    suite.addTests(loader.loadTestsFromTestCase(TestSortKeyScientificNotation))
    suite.addTests(loader.loadTestsFromTestCase(TestSortKeyWithMixedTypes))
    suite.addTests(loader.loadTestsFromTestCase(TestSortKeyEdgeCases))
    suite.addTests(loader.loadTestsFromTestCase(TestSortKeyWithGetString))
    suite.addTests(loader.loadTestsFromTestCase(TestCmpToKeyWorkaround))
    suite.addTests(loader.loadTestsFromTestCase(TestDocumentedBehaviorVsActualBehavior))
    
    # Run with verbosity
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    
    if result.wasSuccessful():
        print("\n✓ ALL TESTS PASSED!")
        return 0
    else:
        print("\n✗ SOME TESTS FAILED!")
        return 1


if __name__ == "__main__":
    sys.exit(run_tests())
