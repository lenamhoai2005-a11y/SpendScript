
import unittest
import tempfile
import os
import sqlite3

from src.database import Database
from src.constants import MAX_AMOUNT


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.db = Database(":memory:")

    def tearDown(self):
        self.db.close()

    # ==========================================
    # 1. Expense Tests
    # ==========================================

    def test_add_expense(self):
        self.db.add_expense(50000, "Food", "Lunch")

        transactions = self.db.get_transactions()

        self.assertEqual(len(transactions), 1)
        self.assertEqual(transactions[0]["type"], "expense")
        self.assertEqual(transactions[0]["amount"], 50000)
        self.assertEqual(transactions[0]["category"], "Food")
        self.assertEqual(transactions[0]["description"], "Lunch")

    # ==========================================
    # 2. Income Tests
    # ==========================================

    def test_add_income(self):
        self.db.add_income(10000000, "Salary")

        transactions = self.db.get_transactions()

        self.assertEqual(len(transactions), 1)
        self.assertEqual(transactions[0]["type"], "income")
        self.assertEqual(transactions[0]["amount"], 10000000)
        self.assertEqual(transactions[0]["source"], "Salary")

    # ==========================================
    # 3. Budget Tests
    # ==========================================

    def test_set_budget(self):
        self.db.set_budget(3000000, "Food")

        budget = self.db.get_budget("Food")

        self.assertIsNotNone(budget)
        self.assertEqual(budget["amount"], 3000000)

    def test_update_existing_budget(self):
        self.db.set_budget(3000000, "Food")
        self.db.set_budget(5000000, "food")

        budgets = self.db.get_all_budgets()

        self.assertEqual(len(budgets), 1)
        self.assertEqual(budgets[0]["amount"], 5000000)
        self.assertEqual(budgets[0]["category"], "Food")

    def test_get_nonexistent_budget(self):
        self.assertIsNone(self.db.get_budget("Travel"))

    def test_empty_budget_category_is_rejected(self):
        invalid_categories = ["", "   "]

        for category in invalid_categories:
            with self.subTest(category=category):
                with self.assertRaises(ValueError):
                    self.db.set_budget(100000, category)

        self.assertEqual(self.db.get_all_budgets(), [])

    # ==========================================
    # 4. Financial Calculation Tests
    # ==========================================

    def test_financial_calculations(self):
        self.db.add_income(10000000, "Salary")
        self.db.add_expense(50000, "Food", "Lunch")
        self.db.add_expense(30000, "Food", "Coffee")

        self.assertEqual(self.db.get_total_income(), 10000000)
        self.assertEqual(self.db.get_total_expenses(), 80000)
        self.assertEqual(self.db.get_balance(), 9920000)

    def test_empty_database_totals(self):
        self.assertEqual(self.db.get_total_income(), 0)
        self.assertEqual(self.db.get_total_expenses(), 0)
        self.assertEqual(self.db.get_balance(), 0)
        self.assertEqual(self.db.get_transactions(), [])
        self.assertEqual(self.db.get_all_budgets(), [])

    def test_negative_balance_is_allowed(self):
        self.db.add_income(100, "Income")
        self.db.add_expense(300, "Food", "Purchase")

        self.assertEqual(self.db.get_balance(), -200)

    def test_expenses_by_category(self):
        self.db.add_expense(50000, "Food", "Lunch")
        self.db.add_expense(30000, "food", "Coffee")
        self.db.add_expense(200000, "Entertainment", "Movie")

        self.assertEqual(
            self.db.get_total_expenses_by_category("FOOD"),
            80000
        )

    def test_budget_status(self):
        self.db.set_budget(100000, "Food")
        self.db.add_expense(50000, "Food", "Lunch")
        self.db.add_expense(70000, "Food", "Dinner")

        status = self.db.get_budget_status("Food")

        self.assertEqual(status["budget"], 100000)
        self.assertEqual(status["total_spent"], 120000)
        self.assertEqual(status["remaining"], -20000)
        self.assertEqual(status["exceeded"], 20000)

    def test_budget_status_without_budget(self):
        self.db.add_expense(50000, "Food", "Lunch")

        self.assertIsNone(self.db.get_budget_status("Food"))

    def test_budget_status_not_exceeded(self):
        self.db.set_budget(100000, "Food")
        self.db.add_expense(30000, "Food", "Lunch")

        status = self.db.get_budget_status("Food")

        self.assertEqual(status["remaining"], 70000)
        self.assertEqual(status["exceeded"], 0)

    # ==========================================
    # 5. Category and Text Normalization Tests
    # ==========================================

    def test_category_case_insensitive(self):
        self.db.set_budget(100000, "Food")
        self.db.set_budget(200000, "FOOD")

        budgets = self.db.get_all_budgets()

        self.assertEqual(len(budgets), 1)
        self.assertEqual(budgets[0]["amount"], 200000)

    def test_category_unicode_normalization(self):
        # Composed: Ă
        composed = "\u0102N UỐNG"

        # Decomposed: A + combining breve
        decomposed = "A\u0306N UỐNG"

        self.assertNotEqual(composed, decomposed)

        self.db.set_budget(100000, composed)
        self.db.set_budget(200000, decomposed)

        budgets = self.db.get_all_budgets()

        self.assertEqual(len(budgets), 1)
        self.assertEqual(budgets[0]["amount"], 200000)

    def test_text_is_trimmed_before_saving(self):
        self.db.add_expense(50000, "  Food  ", "  Lunch  ")

        transaction = self.db.get_transactions()[0]

        self.assertEqual(transaction["category"], "Food")
        self.assertEqual(transaction["description"], "Lunch")

    def test_empty_expense_text_is_rejected(self):
        invalid_cases = [
            ("", "Lunch"),
            ("   ", "Lunch"),
            ("Food", ""),
            ("Food", "   "),
        ]

        for category, description in invalid_cases:
            with self.subTest(
                category=category,
                description=description
            ):
                with self.assertRaises(ValueError):
                    self.db.add_expense(
                        50000,
                        category,
                        description
                    )

        self.assertEqual(self.db.get_transactions(), [])

    def test_empty_income_source_is_rejected(self):
        for source in ["", "   "]:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    self.db.add_income(10000000, source)

        self.assertEqual(self.db.get_transactions(), [])

    # ==========================================
    # 6. Amount Validation Tests
    # ==========================================

    def test_invalid_amount(self):
        with self.assertRaises(ValueError):
            self.db.add_expense(0, "Food", "Lunch")

        with self.assertRaises(ValueError):
            self.db.add_income(-100, "Salary")

        with self.assertRaises(ValueError):
            self.db.set_budget(0, "Food")

    def test_amount_exceeds_maximum(self):
        with self.assertRaises(ValueError):
            self.db.add_expense(
                MAX_AMOUNT + 1,
                "Food",
                "Lunch"
            )

        with self.assertRaises(ValueError):
            self.db.add_income(
                MAX_AMOUNT + 1,
                "Salary"
            )

        with self.assertRaises(ValueError):
            self.db.set_budget(
                MAX_AMOUNT + 1,
                "Food"
            )

    def test_maximum_valid_amount(self):
        self.db.add_income(MAX_AMOUNT, "Salary")

        self.assertEqual(
            self.db.get_total_income(),
            MAX_AMOUNT
        )

    def test_non_integer_amount_is_rejected(self):
        invalid_amounts = [True, False, "100", 50.5]

        for amount in invalid_amounts:
            with self.subTest(amount=amount):
                with self.assertRaises(ValueError):
                    self.db.add_expense(
                        amount,
                        "Food",
                        "Lunch"
                    )

        self.assertEqual(self.db.get_transactions(), [])

    # ==========================================
    # 7. Reset Tests
    # ==========================================

    def test_reset(self):
        self.db.add_income(10000000, "Salary")
        self.db.add_expense(50000, "Food", "Lunch")
        self.db.set_budget(3000000, "Food")

        self.db.reset()

        self.assertEqual(self.db.get_transactions(), [])
        self.assertEqual(self.db.get_all_budgets(), [])

    def test_reset_restarts_transaction_ids(self):
        self.db.add_income(1000, "Salary")
        self.db.add_expense(100, "Food", "Lunch")

        self.db.reset()

        new_id = self.db.add_income(500, "Bonus")

        self.assertEqual(new_id, 1)

    # ==========================================
    # 8. Transaction Tests
    # ==========================================

    def test_methods_work_inside_outer_transaction(self):
        with self.db.transaction():
            self.db.add_expense(50000, "Food", "Lunch")
            self.db.add_income(10000000, "Salary")
            self.db.set_budget(3000000, "Food")

        self.assertEqual(len(self.db.get_transactions()), 2)

        self.assertEqual(
            self.db.get_budget("Food")["amount"],
            3000000
        )

    def test_rollback_discards_all_changes_of_the_run(self):
        with self.assertRaises(RuntimeError):
            with self.db.transaction():
                self.db.add_expense(50000, "Food", "Lunch")
                self.db.add_income(10000000, "Salary")
                self.db.set_budget(3000000, "Food")

                raise RuntimeError("Simulated failure")

        self.assertEqual(self.db.get_transactions(), [])
        self.assertEqual(self.db.get_all_budgets(), [])

    def test_value_error_rolls_back_transaction(self):
        with self.assertRaises(ValueError):
            with self.db.transaction():
                self.db.add_expense(50000, "Food", "Lunch")
                self.db.add_income(0, "Invalid income")

        self.assertEqual(self.db.get_transactions(), [])
        self.assertEqual(self.db.get_all_budgets(), [])

    def test_database_works_after_rollback(self):
        with self.assertRaises(ValueError):
            with self.db.transaction():
                self.db.add_expense(50000, "Food", "Lunch")
                self.db.add_income(0, "Invalid income")

        self.db.add_income(10000000, "Salary")

        self.assertEqual(
            self.db.get_total_income(),
            10000000
        )

        self.assertEqual(
            len(self.db.get_transactions()),
            1
        )

    # ==========================================
    # 9. SQLite Schema Constraint Tests
    # ==========================================

    def test_schema_rejects_invalid_transaction_amount(self):
        self.db.add_expense(50000, "Food", "Lunch")

        with self.assertRaises(sqlite3.IntegrityError):
            self.db.connection.execute(
                """
                UPDATE transactions
                SET amount = 0
                WHERE rowid = (
                    SELECT rowid FROM transactions LIMIT 1
                )
                """
            )

    def test_schema_rejects_invalid_budget_amount(self):
        self.db.set_budget(100000, "Food")

        with self.assertRaises(sqlite3.IntegrityError):
            self.db.connection.execute(
                """
                UPDATE budgets
                SET amount = 0
                WHERE rowid = (
                    SELECT rowid FROM budgets LIMIT 1
                )
                """
            )

    # ==========================================
    # 10. Transaction Structure and Ordering
    # ==========================================

    def test_transaction_nullable_fields(self):
        self.db.add_income(10000000, "Salary")
        self.db.add_expense(50000, "Food", "Lunch")

        transactions = self.db.get_transactions()

        income = next(
            item for item in transactions
            if item["type"] == "income"
        )

        expense = next(
            item for item in transactions
            if item["type"] == "expense"
        )

        self.assertIsNone(income["category"])
        self.assertIsNone(income["description"])
        self.assertIsNotNone(income["source"])

        self.assertIsNone(expense["source"])
        self.assertIsNotNone(expense["category"])
        self.assertIsNotNone(expense["description"])

        self.assertTrue(income["created_at"])
        self.assertTrue(expense["created_at"])

    def test_transactions_are_ordered_by_id(self):
        self.db.add_income(10000000, "Salary")
        self.db.add_expense(50000, "Food", "Lunch")
        self.db.add_expense(30000, "Food", "Coffee")

        transactions = self.db.get_transactions()

        ids = [item["id"] for item in transactions]

        self.assertEqual(ids, sorted(ids))

    # ==========================================
    # 11. Persistence Tests
    # ==========================================

    def test_data_persistence(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = os.path.join(temp_dir, "test.db")

            with Database(db_path) as db:
                db.add_income(10000000, "Salary")
                db.set_budget(3000000, "Food")

            with Database(db_path) as db:
                self.assertEqual(
                    db.get_total_income(),
                    10000000
                )

                self.assertEqual(
                    db.get_budget("Food")["amount"],
                    3000000
                )


if __name__ == "__main__":
    unittest.main()
