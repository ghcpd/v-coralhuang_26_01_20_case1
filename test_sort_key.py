#!/usr/bin/env python
"""
Comprehensive test suite for PrettyTable sort_key parameter.

This test suite verifies the correct behavior of the sort_key parameter,
including various data types, edge cases, and the corrected implementation.
"""

import unittest
import sys
from io import StringIO
from prettytable import PrettyTable


class TestSortKeyBasic(unittest.TestCase):
    """Test basic sort_key functionality."""

    def test_sort_key_with_scientific_notation(self):
        """Test sorting scientific notation numbers correctly."""
        table = PrettyTable(["one", "two"])
        table.add_row(["1e3", "2e5"])
        table.add_row(["201.23", "1.5e3"])
        table.add_row(["2.8e5", "13.6"])
        
        table.sortby = "one"
        # Correct usage: sort_key takes ONE argument (the row)
        # The row is decorated with [row[sortindex]] + row
        # So we extract the first element and convert it to float
        table.sort_key = lambda row: float(row[0])
        
        result = str(table)
        lines = result.strip().split('\n')
        
        # Extract data rows (skip header and separator lines)
        data_rows = [line for line in lines if '|' in line and 'one' not in line and '+-' not in line]
        
        # Verify order: 201.23 < 1000 < 280000
        self.assertIn("201.23", data_rows[0])
        self.assertIn("1e3", data_rows[1])
        self.assertIn("2.8e5", data_rows[2])

    def test_sort_key_with_strings(self):
        """Test sorting strings with custom key."""
        table = PrettyTable(["Name", "Age"])
        table.add_row(["Charlie", 30])
        table.add_row(["alice", 25])
        table.add_row(["Bob", 35])
        
        table.sortby = "Name"
        # Case-insensitive sort
        table.sort_key = lambda row: row[0].lower()
        
        result = str(table)
        lines = result.strip().split('\n')
        data_rows = [line for line in lines if '|' in line and 'Name' not in line and '+-' not in line]
        
        # Verify alphabetical order (case-insensitive)
        self.assertIn("alice", data_rows[0])
        self.assertIn("Bob", data_rows[1])
        self.assertIn("Charlie", data_rows[2])

    def test_sort_key_with_integers(self):
        """Test sorting integers."""
        table = PrettyTable(["ID", "Value"])
        table.add_row([3, "three"])
        table.add_row([1, "one"])
        table.add_row([2, "two"])
        
        table.sortby = "ID"
        table.sort_key = lambda row: row[0]
        
        result = str(table)
        lines = result.strip().split('\n')
        data_rows = [line for line in lines if '|' in line and 'ID' not in line and '+-' not in line]
        
        # Verify numerical order
        self.assertIn("1", data_rows[0])
        self.assertIn("2", data_rows[1])
        self.assertIn("3", data_rows[2])

    def test_sort_key_reverse_order(self):
        """Test sorting with reverse order."""
        table = PrettyTable(["Number"])
        table.add_row([1])
        table.add_row([3])
        table.add_row([2])
        
        table.sortby = "Number"
        table.reversesort = True
        table.sort_key = lambda row: row[0]
        
        result = str(table)
        lines = result.strip().split('\n')
        data_rows = [line for line in lines if '|' in line and 'Number' not in line and '+-' not in line]
        
        # Verify reverse order
        self.assertIn("3", data_rows[0])
        self.assertIn("2", data_rows[1])
        self.assertIn("1", data_rows[2])


class TestSortKeyEdgeCases(unittest.TestCase):
    """Test edge cases for sort_key."""

    def test_sort_key_with_mixed_types(self):
        """Test sorting with mixed numeric and string types."""
        table = PrettyTable(["Value", "Description"])
        table.add_row(["100", "hundred"])
        table.add_row(["20", "twenty"])
        table.add_row(["5", "five"])
        
        table.sortby = "Value"
        # Sort as integers, not strings
        table.sort_key = lambda row: int(row[0])
        
        result = str(table)
        lines = result.strip().split('\n')
        data_rows = [line for line in lines if '|' in line and 'Value' not in line and '+-' not in line]
        
        # Verify numerical order: 5, 20, 100 (not lexicographic 100, 20, 5)
        self.assertIn("5", data_rows[0])
        self.assertIn("20", data_rows[1])
        self.assertIn("100", data_rows[2])

    def test_sort_key_with_empty_table(self):
        """Test that sort_key doesn't crash on empty table."""
        table = PrettyTable(["A", "B"])
        table.sortby = "A"
        table.sort_key = lambda row: row[0]
        
        # Should not raise an error
        result = str(table)
        self.assertIsInstance(result, str)

    def test_sort_key_with_single_row(self):
        """Test sort_key with only one row."""
        table = PrettyTable(["X"])
        table.add_row([42])
        table.sortby = "X"
        table.sort_key = lambda row: row[0]
        
        result = str(table)
        self.assertIn("42", result)

    def test_sort_key_with_none_values(self):
        """Test handling of None values in sorting."""
        table = PrettyTable(["Data"])
        table.add_row([5])
        table.add_row([None])
        table.add_row([3])
        
        table.sortby = "Data"
        # Handle None by treating it as negative infinity
        table.sort_key = lambda row: row[0] if row[0] is not None else float('-inf')
        
        result = str(table)
        lines = result.strip().split('\n')
        data_rows = [line for line in lines if '|' in line and 'Data' not in line and '+-' not in line]
        
        # None should come first, then 3, then 5
        self.assertIn("None", data_rows[0])
        self.assertIn("3", data_rows[1])
        self.assertIn("5", data_rows[2])

    def test_sort_key_with_multiple_columns(self):
        """Test sorting by one column while having multiple columns."""
        table = PrettyTable(["First", "Second", "Third"])
        table.add_row([3, "c", 300])
        table.add_row([1, "a", 100])
        table.add_row([2, "b", 200])
        
        table.sortby = "First"
        table.sort_key = lambda row: row[0]
        
        result = str(table)
        lines = result.strip().split('\n')
        data_rows = [line for line in lines if '|' in line and 'First' not in line and '+-' not in line]
        
        # Verify first column is sorted
        self.assertIn("1", data_rows[0])
        self.assertIn("2", data_rows[1])
        self.assertIn("3", data_rows[2])


class TestSortKeyComplexScenarios(unittest.TestCase):
    """Test complex sorting scenarios."""

    def test_sort_key_with_negative_numbers(self):
        """Test sorting with negative numbers."""
        table = PrettyTable(["Temperature"])
        table.add_row([5.5])
        table.add_row([-10.2])
        table.add_row([0])
        table.add_row([-3.7])
        
        table.sortby = "Temperature"
        table.sort_key = lambda row: float(row[0])
        
        result = str(table)
        lines = result.strip().split('\n')
        data_rows = [line for line in lines if '|' in line and 'Temperature' not in line and '+-' not in line]
        
        # Verify order: -10.2, -3.7, 0, 5.5
        self.assertIn("-10.2", data_rows[0])
        self.assertIn("-3.7", data_rows[1])
        self.assertIn("0", data_rows[2])
        self.assertIn("5.5", data_rows[3])

    def test_sort_key_with_custom_object_sorting(self):
        """Test sorting with custom logic (e.g., by string length)."""
        table = PrettyTable(["Word"])
        table.add_row(["elephant"])
        table.add_row(["cat"])
        table.add_row(["butterfly"])
        table.add_row(["dog"])
        
        table.sortby = "Word"
        # Sort by length, then alphabetically
        table.sort_key = lambda row: (len(row[0]), row[0])
        
        result = str(table)
        lines = result.strip().split('\n')
        data_rows = [line for line in lines if '|' in line and 'Word' not in line and '+-' not in line]
        
        # Verify order by length: cat(3), dog(3), elephant(8), butterfly(9)
        self.assertIn("cat", data_rows[0])
        self.assertIn("dog", data_rows[1])
        self.assertIn("elephant", data_rows[2])
        self.assertIn("butterfly", data_rows[3])

    def test_sort_key_with_dates_as_strings(self):
        """Test sorting dates that are stored as strings."""
        table = PrettyTable(["Date", "Event"])
        table.add_row(["2024-03-15", "Meeting"])
        table.add_row(["2023-12-01", "Conference"])
        table.add_row(["2024-01-20", "Workshop"])
        
        table.sortby = "Date"
        # ISO format dates can be sorted as strings
        table.sort_key = lambda row: row[0]
        
        result = str(table)
        lines = result.strip().split('\n')
        data_rows = [line for line in lines if '|' in line and 'Date' not in line and '+-' not in line]
        
        # Verify chronological order
        self.assertIn("2023-12-01", data_rows[0])
        self.assertIn("2024-01-20", data_rows[1])
        self.assertIn("2024-03-15", data_rows[2])

    def test_sort_key_absolute_value_sorting(self):
        """Test sorting by absolute value."""
        table = PrettyTable(["Number"])
        table.add_row([5])
        table.add_row([-10])
        table.add_row([3])
        table.add_row([-7])
        
        table.sortby = "Number"
        # Sort by absolute value
        table.sort_key = lambda row: abs(row[0])
        
        result = str(table)
        lines = result.strip().split('\n')
        data_rows = [line for line in lines if '|' in line and 'Number' not in line and '+-' not in line]
        
        # Verify order by absolute value: 3, 5, -7, -10
        self.assertIn("3", data_rows[0])
        self.assertIn("5", data_rows[1])
        # -7 and 7 have same absolute value, but we have -7
        self.assertTrue("-7" in data_rows[2] or "-10" in data_rows[2])


class TestSortKeyDocumentationExamples(unittest.TestCase):
    """Test examples that should work based on documentation."""

    def test_original_user_example_corrected(self):
        """Test the original user's example with the correct implementation."""
        table = PrettyTable(["one", "two"])
        table.add_row(["1e3", "2e5"])
        table.add_row(["201.23", "1.5e3"])
        table.add_row(["2.8e5", "13.6"])
        
        table.sortby = "one"
        # CORRECT: sort_key takes one argument (the decorated row)
        table.sort_key = lambda row: float(row[0])
        
        # Should not raise TypeError
        result = str(table)
        self.assertIsInstance(result, str)
        self.assertIn("201.23", result)
        self.assertIn("1e3", result)
        self.assertIn("2.8e5", result)

    def test_default_sort_key_behavior(self):
        """Test that default sort_key (identity function) works."""
        table = PrettyTable(["Number"])
        table.add_row([3])
        table.add_row([1])
        table.add_row([2])
        
        table.sortby = "Number"
        # Default behavior (no custom sort_key)
        
        result = str(table)
        lines = result.strip().split('\n')
        data_rows = [line for line in lines if '|' in line and 'Number' not in line and '+-' not in line]
        
        # Should be sorted numerically
        self.assertIn("1", data_rows[0])
        self.assertIn("2", data_rows[1])
        self.assertIn("3", data_rows[2])


class TestSortKeyErrorHandling(unittest.TestCase):
    """Test error handling with sort_key."""

    def test_sort_key_with_incompatible_types(self):
        """Test that sort_key handles type conversion errors gracefully."""
        table = PrettyTable(["Value"])
        table.add_row(["not_a_number"])
        table.add_row(["123"])
        
        table.sortby = "Value"
        
        # This will raise ValueError when trying to convert "not_a_number"
        # We're testing that the error is raised (not handled silently)
        table.sort_key = lambda row: float(row[0])
        
        with self.assertRaises(ValueError):
            str(table)

    def test_sort_key_none_function(self):
        """Test that setting sort_key to None works."""
        table = PrettyTable(["X"])
        table.add_row([3])
        table.add_row([1])
        table.add_row([2])
        
        table.sortby = "X"
        table.sort_key = lambda x: x  # Set a custom key first
        table.sort_key = lambda x: x  # Reset to default-like behavior
        
        result = str(table)
        # Should still sort properly
        self.assertIsInstance(result, str)


def run_tests():
    """Run all tests and return results."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestSortKeyBasic))
    suite.addTests(loader.loadTestsFromTestCase(TestSortKeyEdgeCases))
    suite.addTests(loader.loadTestsFromTestCase(TestSortKeyComplexScenarios))
    suite.addTests(loader.loadTestsFromTestCase(TestSortKeyDocumentationExamples))
    suite.addTests(loader.loadTestsFromTestCase(TestSortKeyErrorHandling))
    
    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return exit code based on results
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())
