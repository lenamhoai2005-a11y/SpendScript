
import unittest
import tempfile
import os

from src.ast_nodes import (
    Program,
    NumberExpr,
    BinaryExpr,
    BinaryOp,
    SpendStmt,
    EarnStmt,
    BudgetStmt,
    CheckBudgetStmt,
    ShowStmt,
    ShowType,
)
from src.database import Database
from src.interpreter import Interpreter
from src.errors import Category


class TestInterpreter(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test.db")

        self.db = Database(self.db_path)
        self.interpreter = Interpreter(self.db)

    def tearDown(self):
        self.db.close()
        self.temp_dir.cleanup()

    # Helper methods

    def number(self, value, line=1):
        return NumberExpr(value=value, line=line)

    def binary(self, left, operator, right, line=1):
        return BinaryExpr(
            left=left,
            operator=operator,
            right=right,
            line=line,
        )

    def program(self, *statements):
        return Program(statements=tuple(statements))

    # Expense

    def test_execute_spend(self):
        self.db.add_income(10000000, "Salary")

        outputs, warnings = self.interpreter.execute(
            self.program(
                SpendStmt(
                    self.number(50000),
                    "Food",
                    "Lunch",
                    1,
                )
            )
        )

        self.assertEqual(len(outputs), 1)
        self.assertEqual(outputs[0]["type"], "expense")
        self.assertEqual(outputs[0]["amount"], 50000)
        self.assertEqual(outputs[0]["category"], "Food")
        self.assertEqual(outputs[0]["description"], "Lunch")
        self.assertEqual(warnings, [])

        self.assertEqual(self.db.get_total_expenses(), 50000)

    # Income

    def test_execute_earn(self):
        outputs, warnings = self.interpreter.execute(
            self.program(
                EarnStmt(
                    self.number(1000000),
                    "Salary",
                    1,
                )
            )
        )

        self.assertEqual(len(outputs), 1)
        self.assertEqual(outputs[0]["type"], "income")
        self.assertEqual(outputs[0]["amount"], 1000000)
        self.assertEqual(outputs[0]["source"], "Salary")
        self.assertEqual(warnings, [])

        self.assertEqual(self.db.get_total_income(), 1000000)

    # Budget

    def test_execute_budget(self):
        outputs, warnings = self.interpreter.execute(
            self.program(
                BudgetStmt(
                    self.number(100000),
                    "Food",
                    1,
                )
            )
        )

        self.assertEqual(len(outputs), 1)
        self.assertEqual(outputs[0]["type"], "budget")
        self.assertEqual(outputs[0]["amount"], 100000)
        self.assertEqual(outputs[0]["category"], "Food")
        self.assertEqual(warnings, [])

        budget = self.db.get_budget("Food")
        self.assertEqual(budget["amount"], 100000)

    def test_execute_check_budget(self):
        self.db.add_income(1000000, "Salary")
        self.db.set_budget(100000, "Food")
        self.db.add_expense(30000, "Food", "Lunch")

        outputs, warnings = self.interpreter.execute(
            self.program(
                CheckBudgetStmt("Food", 1)
            )
        )

        self.assertEqual(len(outputs), 1)
        self.assertEqual(outputs[0]["type"], "budget_status")
        self.assertEqual(outputs[0]["budget"], 100000)
        self.assertEqual(outputs[0]["total_spent"], 30000)
        self.assertEqual(outputs[0]["remaining"], 70000)
        self.assertEqual(outputs[0]["exceeded"], 0)
        self.assertEqual(warnings, [])

    def test_check_budget_without_existing_budget(self):
        outputs, warnings = self.interpreter.execute(
            self.program(
                CheckBudgetStmt("Food", 1)
            )
        )

        self.assertEqual(len(outputs), 1)
        self.assertEqual(outputs[0]["type"], "budget_status")
        self.assertIn("No budget set", outputs[0]["message"])
        self.assertEqual(warnings, [])

    # Show statements

    def test_show_balance(self):
        self.db.add_income(1000000, "Salary")
        self.db.add_expense(200000, "Food", "Lunch")

        outputs, warnings = self.interpreter.execute(
            self.program(
                ShowStmt(ShowType.BALANCE, 1)
            )
        )

        self.assertEqual(outputs[0]["type"], "balance")
        self.assertEqual(outputs[0]["value"], 800000)
        self.assertEqual(warnings, [])

    def test_show_transactions(self):
        self.db.add_income(1000000, "Salary")

        outputs, warnings = self.interpreter.execute(
            self.program(
                ShowStmt(ShowType.TRANSACTIONS, 1)
            )
        )

        self.assertEqual(outputs[0]["type"], "transactions")
        self.assertEqual(len(outputs[0]["value"]), 1)
        self.assertEqual(warnings, [])

    def test_show_total_expenses(self):
        self.db.add_income(1000000, "Salary")
        self.db.add_expense(50000, "Food", "Lunch")

        outputs, warnings = self.interpreter.execute(
            self.program(
                ShowStmt(ShowType.TOTAL_EXPENSES, 1)
            )
        )

        self.assertEqual(outputs[0]["type"], "total_expenses")
        self.assertEqual(outputs[0]["value"], 50000)
        self.assertEqual(warnings, [])

    def test_show_total_income(self):
        self.db.add_income(1000000, "Salary")

        outputs, warnings = self.interpreter.execute(
            self.program(
                ShowStmt(ShowType.TOTAL_INCOME, 1)
            )
        )

        self.assertEqual(outputs[0]["type"], "total_income")
        self.assertEqual(outputs[0]["value"], 1000000)
        self.assertEqual(warnings, [])

    # Expression evaluation

    def test_execute_expression(self):
        expression = self.binary(
            self.number(10000),
            BinaryOp.ADD,
            self.binary(
                self.number(20000),
                BinaryOp.MULTIPLY,
                self.number(2),
            ),
        )

        self.db.add_income(1000000, "Salary")

        outputs, warnings = self.interpreter.execute(
            self.program(
                SpendStmt(
                    expression,
                    "Food",
                    "Shopping",
                    1,
                )
            )
        )

        self.assertEqual(outputs[0]["amount"], 50000)
        self.assertEqual(warnings, [])

    # Warnings

    def test_budget_warning(self):
        self.db.add_income(10000000, "Salary")
        self.db.set_budget(100000, "Food")

        outputs, warnings = self.interpreter.execute(
            self.program(
                SpendStmt(
                    self.number(150000),
                    "Food",
                    "Shopping",
                    1,
                )
            )
        )

        self.assertEqual(len(warnings), 1)
        self.assertEqual(warnings[0].category, Category.BUDGET)

    def test_balance_warning(self):
        outputs, warnings = self.interpreter.execute(
            self.program(
                EarnStmt(self.number(100000), "Salary", 1),
                SpendStmt(self.number(200000), "Food", "Shopping", 2),
            )
        )

        self.assertEqual(len(warnings), 1)
        self.assertEqual(warnings[0].category, Category.BALANCE)

    def test_multiple_warnings_for_one_expense(self):
        self.db.set_budget(50000, "Food")

        outputs, warnings = self.interpreter.execute(
            self.program(
                SpendStmt(
                    self.number(100000),
                    "Food",
                    "Shopping",
                    1,
                )
            )
        )

        self.assertEqual(len(warnings), 2)
        self.assertEqual(warnings[0].category, Category.BUDGET)
        self.assertEqual(warnings[1].category, Category.BALANCE)

    def test_budget_warning_text_matches_spec(self):
        self.db.add_income(10000000, "Salary")
        self.db.set_budget(100000, "Food")

        outputs, warnings = self.interpreter.execute(
            self.program(
                SpendStmt(self.number(80000), "Food", "Lunch", 1),
                SpendStmt(self.number(50000), "Food", "Dinner", 2),
            )
        )

        self.assertEqual(len(warnings), 1)
        self.assertEqual(
            warnings[0].message,
            "Budget exceeded for Food.\n"
            "Budget: 100000\n"
            "Total spent: 130000\n"
            "Exceeded: 30000"
        )
        self.assertEqual(warnings[0].line, 2)

    def test_balance_warning_text_matches_spec(self):
        outputs, warnings = self.interpreter.execute(
            self.program(
                EarnStmt(self.number(100000), "Salary", 1),
                SpendStmt(
                    self.number(200000),
                    "Food",
                    "Shopping",
                    2,
                ),
            )
        )

        self.assertEqual(len(warnings), 1)
        self.assertEqual(
            warnings[0].message,
            "Insufficient balance.\n"
            "Current balance: -100000"
        )
        self.assertEqual(warnings[0].line, 2)

    # Output order

    def test_output_order(self):
        self.db.add_income(1000000, "Salary")

        outputs, warnings = self.interpreter.execute(
            self.program(
                BudgetStmt(self.number(300000), "Food", 1),
                SpendStmt(self.number(50000), "Food", "Lunch", 2),
                ShowStmt(ShowType.BALANCE, 3),
            )
        )

        self.assertEqual(
            [item["type"] for item in outputs],
            ["budget", "expense", "balance"],
        )
        self.assertEqual(warnings, [])

    # Transaction rollback

    def test_rollback_when_execution_fails(self):
        with self.assertRaises(TypeError):
            self.interpreter.execute(
                self.program(
                    EarnStmt(self.number(100000), "Salary", 1),
                    object(),
                )
            )

        self.assertEqual(self.db.get_total_income(), 0)

    # State reset

    def test_outputs_and_warnings_reset_between_runs(self):
        self.db.add_income(1000000, "Salary")

        self.interpreter.execute(
            self.program(
                SpendStmt(self.number(50000), "Food", "Lunch", 1)
            )
        )

        outputs, warnings = self.interpreter.execute(
            self.program(
                ShowStmt(ShowType.BALANCE, 1)
            )
        )

        self.assertEqual(len(outputs), 1)
        self.assertEqual(outputs[0]["type"], "balance")
        self.assertEqual(warnings, [])

    # Invalid input

    def test_invalid_program(self):
        with self.assertRaises(TypeError):
            self.interpreter.execute(None)


if __name__ == "__main__":
    unittest.main()
