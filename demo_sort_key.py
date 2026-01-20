#!/usr/bin/env python
"""
Demonstration of the CORRECT usage of PrettyTable's sort_key parameter.

This script shows the original problem and the corrected solution.
"""

import prettytable as pt


def demonstrate_incorrect_usage():
    """Show what happens with the INCORRECT usage (as per old documentation)."""
    print("=" * 70)
    print("INCORRECT USAGE (Based on Old Documentation)")
    print("=" * 70)
    print("\nCode:")
    print("""
table = pt.PrettyTable(["one", "two"])
table.add_row(["1e3", "2e5"])
table.add_row(["201.23", "1.5e3"])
table.add_row(["2.8e5", "13.6"])
table.sortby = "one"
table.sort_key = lambda l1, l2: float(l1[0]) < float(l2[0])  # WRONG: 2 args
print(table)
""")
    
    print("\nTrying to execute...")
    try:
        table = pt.PrettyTable(["one", "two"])
        table.add_row(["1e3", "2e5"])
        table.add_row(["201.23", "1.5e3"])
        table.add_row(["2.8e5", "13.6"])
        table.sortby = "one"
        table.sort_key = lambda l1, l2: float(l1[0]) < float(l2[0])
        print(table)
    except TypeError as e:
        print(f"\n❌ ERROR: {e}")
        print("    This is because sort_key expects 1 argument, not 2!")
    
    print("\n")


def demonstrate_correct_usage():
    """Show the CORRECT usage."""
    print("=" * 70)
    print("CORRECT USAGE (Key Function with 1 Argument)")
    print("=" * 70)
    print("\nCode:")
    print("""
table = pt.PrettyTable(["one", "two"])
table.add_row(["1e3", "2e5"])
table.add_row(["201.23", "1.5e3"])
table.add_row(["2.8e5", "13.6"])
table.sortby = "one"
table.sort_key = lambda row: float(row[0])  # CORRECT: 1 arg
print(table)
""")
    
    print("\nExecuting...")
    table = pt.PrettyTable(["one", "two"])
    table.add_row(["1e3", "2e5"])
    table.add_row(["201.23", "1.5e3"])
    table.add_row(["2.8e5", "13.6"])
    table.sortby = "one"
    table.sort_key = lambda row: float(row[0])
    
    print("\n✓ SUCCESS! Table sorted by numeric value:\n")
    print(table)
    print("\nNote: 201.23 < 1000 (1e3) < 280000 (2.8e5)")
    print("\n")


def demonstrate_more_examples():
    """Show additional usage examples."""
    print("=" * 70)
    print("ADDITIONAL EXAMPLES")
    print("=" * 70)
    
    # Example 1: Case-insensitive sorting
    print("\n1. Case-Insensitive String Sorting")
    print("-" * 40)
    table = pt.PrettyTable(["Name", "Score"])
    table.add_row(["charlie", 85])
    table.add_row(["Alice", 92])
    table.add_row(["Bob", 78])
    table.sortby = "Name"
    table.sort_key = lambda row: row[0].lower()
    print(table)
    
    # Example 2: Sort by string length
    print("\n2. Sort by String Length")
    print("-" * 40)
    table = pt.PrettyTable(["Word", "Definition"])
    table.add_row(["elephant", "Large mammal"])
    table.add_row(["cat", "Feline"])
    table.add_row(["butterfly", "Insect"])
    table.sortby = "Word"
    table.sort_key = lambda row: (len(row[0]), row[0])
    print(table)
    
    # Example 3: Sort by absolute value
    print("\n3. Sort by Absolute Value")
    print("-" * 40)
    table = pt.PrettyTable(["Number", "Description"])
    table.add_row([5, "positive five"])
    table.add_row([-10, "negative ten"])
    table.add_row([3, "positive three"])
    table.add_row([-7, "negative seven"])
    table.sortby = "Number"
    table.sort_key = lambda row: abs(row[0])
    print(table)
    
    # Example 4: String to integer sorting
    print("\n4. String to Integer Sorting")
    print("-" * 40)
    table = pt.PrettyTable(["ID", "Name"])
    table.add_row(["100", "Alice"])
    table.add_row(["20", "Bob"])
    table.add_row(["5", "Charlie"])
    table.sortby = "ID"
    print("Without sort_key (lexicographic):")
    print(table)
    
    table.sort_key = lambda row: int(row[0])
    print("\nWith sort_key (numeric):")
    print(table)
    print()


def main():
    """Run all demonstrations."""
    print("\n")
    print("#" * 70)
    print("# PrettyTable sort_key Parameter - Correct Usage Demo")
    print("#" * 70)
    print()
    
    # Show the problem
    demonstrate_incorrect_usage()
    
    # Show the solution
    demonstrate_correct_usage()
    
    # Show more examples
    demonstrate_more_examples()
    
    print("=" * 70)
    print("KEY TAKEAWAYS")
    print("=" * 70)
    print("""
1. sort_key takes ONE argument (the row), not two
2. The row is in "decorated" form: [sort_column_value, original_columns...]
3. row[0] contains the value from the column specified by sortby
4. Return a comparable value (int, float, str, tuple, etc.)
5. This follows Python's standard list.sort(key=...) pattern

For more examples and complete documentation, see CHANGES.md
""")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()
