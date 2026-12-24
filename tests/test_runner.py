
import unittest
import tempfile
import os
from unittest.mock import patch

from src.database import Database
from src.runner import run_source


class TestRunner(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(
            self.temp_dir.name,
            "test.db"
        )

        self.db = Database(self.db_path)

    def tearDown(self):
        self.db.close()
        self.temp_dir.cleanup()

    def test_successful_program(self):
        source = """
earn 10000000 from "Salary"
spend 330000 for "Food" note "Shopping"
show balance
show total expenses
show total income
"""

        result = run_source(source, self.db)

        self.assertTrue(result.success)

        self.assertIn(
            ("output", "Current balance: 9670000"),
            result.items
        )

        self.assertIn(
            ("output", "Total expenses: 330000"),
            result.items
        )

        self.assertIn(
            ("output", "Total income: 10000000"),
            result.items
        )

    def test_lexical_error(self):
        source = """
spend 50000 for "Food" note "Lunch"
unknown
"""

        result = run_source(source, self.db)

        self.assertFalse(result.success)
        self.assertTrue(
            all(kind == "error" for kind, text in result.items)
        )

        self.assertEqual(
            self.db.get_total_expenses(),
            0
        )

    def test_syntax_error(self):
        source = """
spend 50000 "Food" note "Lunch"
"""

        result = run_source(source, self.db)

        self.assertFalse(result.success)
        self.assertTrue(
            all(kind == "error" for kind, text in result.items)
        )

        self.assertEqual(
            self.db.get_total_expenses(),
            0
        )

    def test_semantic_error(self):
        source = """
spend 0 for "Food" note "Lunch"
"""

        result = run_source(source, self.db)

        self.assertFalse(result.success)
        self.assertTrue(
            all(kind == "error" for kind, text in result.items)
        )

        self.assertEqual(
            self.db.get_total_expenses(),
            0
        )

    def test_runtime_error_and_rollback(self):
        source = """
earn 100000 from "Salary"
spend 50000 for "Food" note "Lunch"
"""

        with patch.object(
            self.db,
            "add_expense",
            side_effect=RuntimeError("Database failure")
        ):
            result = run_source(source, self.db)

        self.assertFalse(result.success)

        self.assertEqual(len(result.items), 1)
        self.assertEqual(result.items[0][0], "error")
        self.assertIn(
            "Database failure",
            result.items[0][1]
        )

        # The earlier income must also be rolled back.
        self.assertEqual(
            self.db.get_total_income(),
            0
        )

        self.assertEqual(
            self.db.get_total_expenses(),
            0
        )

    def test_warning_is_returned_correctly(self):
        source = """
earn 100000 from "Salary"
spend 200000 for "Food" note "Shopping"
"""

        result = run_source(source, self.db)

        self.assertTrue(result.success)

        warning_items = [
            item for item in result.items
            if item[0] == "warning"
        ]

        self.assertEqual(len(warning_items), 1)

        self.assertIn(
            "Insufficient balance",
            warning_items[0][1]
        )

    def test_running_program_twice_accumulates_data(self):
        source = """
earn 100000 from "Salary"
spend 10000 for "Food" note "Lunch"
"""

        first_result = run_source(source, self.db)
        second_result = run_source(source, self.db)

        self.assertTrue(first_result.success)
        self.assertTrue(second_result.success)

        self.assertEqual(
            self.db.get_total_income(),
            200000
        )

        self.assertEqual(
            self.db.get_total_expenses(),
            20000
        )


if __name__ == "__main__":
    unittest.main()
