
import unittest

from src.formatter import (
    format_output,
    format_diagnostic,
)

from src.errors import (
    Diagnostic,
    Severity,
    Category,
)


class TestFormatter(unittest.TestCase):

    # ==========================================
    # Expense Formatting
    # ==========================================

    def test_format_expense(self):
        item = {
            "type": "expense",
            "id": 1,
            "amount": 50000,
            "category": "Food",
            "description": "Lunch",
        }

        result = format_output(item)

        self.assertEqual(
            result,
            "Expense recorded: 50000 for Food (Lunch)."
        )

    # ==========================================
    # Income Formatting
    # ==========================================

    def test_format_income(self):
        item = {
            "type": "income",
            "id": 1,
            "amount": 10000000,
            "source": "Salary",
        }

        result = format_output(item)

        self.assertEqual(
            result,
            "Income recorded: 10000000 from Salary."
        )

    # ==========================================
    # Budget Formatting
    # ==========================================

    def test_format_budget(self):
        item = {
            "type": "budget",
            "amount": 3000000,
            "category": "Food",
        }

        result = format_output(item)

        self.assertEqual(
            result,
            "Budget set: 3000000 for Food."
        )

    # ==========================================
    # Budget Status Formatting
    # ==========================================

    def test_format_budget_status_not_exceeded(self):
        item = {
            "type": "budget_status",
            "category": "Food",
            "budget": 100000,
            "total_spent": 70000,
            "remaining": 30000,
            "exceeded": 0,
        }

        result = format_output(item)

        expected = (
            "Budget for Food:\n"
            "Budget: 100000\n"
            "Total spent: 70000\n"
            "Remaining: 30000"
        )

        self.assertEqual(result, expected)

    def test_format_budget_status_exceeded(self):
        item = {
            "type": "budget_status",
            "category": "Food",
            "budget": 100000,
            "total_spent": 130000,
            "remaining": -30000,
            "exceeded": 30000,
        }

        result = format_output(item)

        expected = (
            "Budget for Food:\n"
            "Budget: 100000\n"
            "Total spent: 130000\n"
            "Remaining: 0\n"
            "Exceeded: 30000"
        )

        self.assertEqual(result, expected)

    def test_format_budget_status_zero_remaining(self):
        item = {
            "type": "budget_status",
            "category": "Food",
            "budget": 100000,
            "total_spent": 100000,
            "remaining": 0,
            "exceeded": 0,
        }

        result = format_output(item)

        self.assertNotIn("Exceeded:", result)
        self.assertIn("Remaining: 0", result)

    def test_format_budget_without_existing_budget(self):
        item = {
            "type": "budget_status",
            "category": "Food",
            "message": "No budget set for 'Food'.",
        }

        result = format_output(item)

        self.assertEqual(
            result,
            "No budget set for 'Food'."
        )

    # ==========================================
    # Balance Formatting
    # ==========================================

    def test_format_balance(self):
        item = {
            "type": "balance",
            "value": 9500000,
        }

        result = format_output(item)

        self.assertEqual(
            result,
            "Current balance: 9500000"
        )

    def test_format_negative_balance(self):
        item = {
            "type": "balance",
            "value": -100000,
        }

        result = format_output(item)

        self.assertEqual(
            result,
            "Current balance: -100000"
        )

    # ==========================================
    # Transaction Formatting
    # ==========================================

    def test_format_empty_transactions(self):
        item = {
            "type": "transactions",
            "value": [],
        }

        result = format_output(item)

        self.assertEqual(
            result,
            "No transactions found."
        )

    def test_format_income_transaction(self):
        item = {
            "type": "transactions",
            "value": [
                {
                    "id": 1,
                    "created_at": "2026-12-13 08:30:00",
                    "type": "income",
                    "amount": 10000000,
                    "source": "Salary",
                    "category": None,
                    "description": None,
                }
            ],
        }

        result = format_output(item)

        expected = (
            "Transaction History:\n"
            "#1 | 2026-12-13 08:30:00 | "
            "income  | 10000000 | Salary"
        )

        self.assertEqual(result, expected)

    def test_format_expense_transaction(self):
        item = {
            "type": "transactions",
            "value": [
                {
                    "id": 2,
                    "created_at": "2026-12-13 08:31:00",
                    "type": "expense",
                    "amount": 50000,
                    "category": "Food",
                    "description": "Lunch",
                    "source": None,
                }
            ],
        }

        result = format_output(item)

        expected = (
            "Transaction History:\n"
            "#2 | 2026-12-13 08:31:00 | "
            "expense | 50000    | Food | Lunch"
        )

        self.assertEqual(result, expected)

    def test_format_multiple_transactions(self):
        item = {
            "type": "transactions",
            "value": [
                {
                    "id": 1,
                    "created_at": "2026-12-13 08:30:00",
                    "type": "income",
                    "amount": 10000000,
                    "source": "Salary",
                    "category": None,
                    "description": None,
                },
                {
                    "id": 2,
                    "created_at": "2026-12-13 08:31:00",
                    "type": "expense",
                    "amount": 50000,
                    "category": "Food",
                    "description": "Lunch",
                    "source": None,
                },
            ],
        }

        result = format_output(item)

        lines = result.splitlines()

        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[0].startswith("Transaction History:"))
        self.assertIn("#1", lines[1])
        self.assertIn("#2", lines[2])

    # ==========================================
    # Total Formatting
    # ==========================================

    def test_format_total_expenses(self):
        item = {
            "type": "total_expenses",
            "value": 250000,
        }

        result = format_output(item)

        self.assertEqual(
            result,
            "Total expenses: 250000"
        )

    def test_format_total_income(self):
        item = {
            "type": "total_income",
            "value": 10000000,
        }

        result = format_output(item)

        self.assertEqual(
            result,
            "Total income: 10000000"
        )

    # ==========================================
    # Diagnostic Formatting
    # ==========================================

    def test_format_warning(self):
        diagnostic = Diagnostic(
            Severity.WARNING,
            Category.BUDGET,
            "Budget exceeded for Food.",
            3
        )

        item = {
            "type": "warning",
            "diagnostic": diagnostic,
        }

        result = format_output(item)

        self.assertEqual(
            result,
            "Warning (line 3): Budget exceeded for Food."
        )

    def test_format_error_diagnostic(self):
        diagnostic = Diagnostic(
            Severity.ERROR,
            Category.SEMANTIC,
            "Transaction amount must be greater than zero.",
            2
        )

        result = format_diagnostic(diagnostic)

        self.assertEqual(
            result,
            (
                "Semantic Error (line 2): "
                "Transaction amount must be greater than zero."
            )
        )

    def test_format_diagnostic_without_line(self):
        diagnostic = Diagnostic(
            Severity.ERROR,
            Category.LEXICAL,
            "Invalid character."
        )

        result = format_diagnostic(diagnostic)

        self.assertEqual(
            result,
            "Lexical Error: Invalid character."
        )

    # ==========================================
    # Invalid Input
    # ==========================================

    def test_format_output_invalid_input(self):

        with self.assertRaises(TypeError):
            format_output("invalid")

    def test_format_diagnostic_invalid_input(self):

        with self.assertRaises(TypeError):
            format_diagnostic("invalid")

    def test_format_unsupported_output_type(self):

        item = {
            "type": "unknown",
        }

        with self.assertRaises(ValueError):
            format_output(item)


if __name__ == "__main__":
    unittest.main()
