
import unittest

from src.semantic import SemanticAnalyzer, analyze, MAX_AMOUNT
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
from src.errors import Severity, Category


class TestSemanticAnalyzer(unittest.TestCase):

    def setUp(self):
        self.analyzer = SemanticAnalyzer()

    # =========================
    # Helper methods
    # =========================

    def number(self, value, line=1):
        return NumberExpr(value, line)

    def binary(self, left, operator, right, line=1):
        return BinaryExpr(left, operator, right, line)

    def program(self, *statements):
        return Program(tuple(statements))

    def analyze_statement(self, statement):
        return self.analyzer.analyze(
            self.program(statement)
        )

    # =========================
    # Valid statements
    # =========================

    def test_valid_spend_statement(self):
        statement = SpendStmt(
            self.number(50000),
            "Food",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)
        self.assertEqual(errors, [])

    def test_valid_earn_statement(self):
        statement = EarnStmt(
            self.number(10000000),
            "Salary",
            1
        )

        errors = self.analyze_statement(statement)
        self.assertEqual(errors, [])

    def test_valid_budget_statement(self):
        statement = BudgetStmt(
            self.number(3000000),
            "Food",
            1
        )

        errors = self.analyze_statement(statement)
        self.assertEqual(errors, [])

    def test_valid_check_budget_statement(self):
        statement = CheckBudgetStmt("Food", 1)

        errors = self.analyze_statement(statement)
        self.assertEqual(errors, [])

    def test_valid_show_statement(self):
        statement = ShowStmt(ShowType.BALANCE, 1)

        errors = self.analyze_statement(statement)
        self.assertEqual(errors, [])

    # =========================
    # Amount validation
    # =========================

    def test_zero_transaction_amount(self):
        statement = SpendStmt(
            self.number(0),
            "Food",
            "Lunch",
            2
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Transaction amount must be greater than zero."
        )
        self.assertEqual(errors[0].line, 2)

    def test_negative_transaction_amount(self):
        statement = SpendStmt(
            self.number(-100),
            "Food",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Transaction amount must be greater than zero."
        )

    def test_negative_expression_amount(self):
        # 10 - 20 = -10
        expression = self.binary(
            self.number(10),
            BinaryOp.SUBTRACT,
            self.number(20)
        )

        statement = SpendStmt(
            expression,
            "Food",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Transaction amount must be greater than zero."
        )

    def test_zero_income_amount(self):
        statement = EarnStmt(
            self.number(0),
            "Salary",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Transaction amount must be greater than zero."
        )

    def test_zero_budget_amount(self):
        statement = BudgetStmt(
            self.number(0),
            "Food",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Budget amount must be greater than zero."
        )

    def test_amount_exceeds_maximum(self):
        statement = SpendStmt(
            self.number(MAX_AMOUNT + 1),
            "Food",
            "Lunch",
            3
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            f"Transaction amount must not exceed {MAX_AMOUNT}."
        )
        self.assertEqual(errors[0].line, 3)

    def test_budget_exceeds_maximum(self):
        statement = BudgetStmt(
            self.number(MAX_AMOUNT + 1),
            "Food",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            f"Budget amount must not exceed {MAX_AMOUNT}."
        )

    def test_amount_at_maximum_is_valid(self):
        statement = EarnStmt(
            self.number(MAX_AMOUNT),
            "Salary",
            1
        )

        errors = self.analyze_statement(statement)
        self.assertEqual(errors, [])

    def test_expression_exceeds_maximum(self):
        # 999999999999 * 2 exceeds MAX_AMOUNT
        expression = self.binary(
            self.number(999999999999),
            BinaryOp.MULTIPLY,
            self.number(2)
        )

        statement = SpendStmt(
            expression,
            "Food",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            f"Transaction amount must not exceed {MAX_AMOUNT}."
        )

    def test_large_intermediate_result_final_valid(self):
        # 2000000000000 - 1999999999000 = 1000
        expression = self.binary(
            self.number(2000000000000),
            BinaryOp.SUBTRACT,
            self.number(1999999999000)
        )

        statement = SpendStmt(
            expression,
            "Food",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(errors, [])

    # =========================
    # Text validation
    # =========================

    def test_empty_category(self):
        statement = SpendStmt(
            self.number(100),
            "",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Category cannot be empty."
        )

    def test_whitespace_category(self):
        statement = SpendStmt(
            self.number(100),
            "   ",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Category cannot be empty."
        )

    def test_empty_description(self):
        statement = SpendStmt(
            self.number(100),
            "Food",
            "",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Description cannot be empty."
        )

    def test_whitespace_description(self):
        statement = SpendStmt(
            self.number(100),
            "Food",
            "   ",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Description cannot be empty."
        )

    def test_empty_income_source(self):
        statement = EarnStmt(
            self.number(100),
            "",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Income source cannot be empty."
        )

    def test_empty_budget_category(self):
        statement = BudgetStmt(
            self.number(100),
            "",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Category cannot be empty."
        )

    def test_empty_check_budget_category(self):
        statement = CheckBudgetStmt("", 1)

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Category cannot be empty."
        )

    # =========================
    # Expression validation
    # =========================

    def test_division_by_zero(self):
        expression = self.binary(
            self.number(100),
            BinaryOp.DIVIDE,
            self.number(0)
        )

        statement = SpendStmt(
            expression,
            "Food",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Division by zero is not allowed."
        )

    def test_non_integer_division(self):
        expression = self.binary(
            self.number(100),
            BinaryOp.DIVIDE,
            self.number(3)
        )

        statement = SpendStmt(
            expression,
            "Food",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Division result must be an integer."
        )

    def test_negative_intermediate_result(self):
        # (0 - 100) + 200 = 100
        negative = self.binary(
            self.number(0),
            BinaryOp.SUBTRACT,
            self.number(100)
        )

        expression = self.binary(
            negative,
            BinaryOp.ADD,
            self.number(200)
        )

        statement = SpendStmt(
            expression,
            "Food",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(errors, [])

    def test_error_line_comes_from_division_node(self):
        # Statement is on line 1, division is on line 3.
        division = BinaryExpr(
            self.number(100, 3),
            BinaryOp.DIVIDE,
            self.number(0, 3),
            line=3
        )

        statement = SpendStmt(
            division,
            "Food",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0].message,
            "Division by zero is not allowed."
        )
        self.assertEqual(errors[0].line, 3)

    # =========================
    # Multiple errors
    # =========================

    def test_multiple_errors_in_one_statement(self):
        statement = SpendStmt(
            self.number(0),
            "",
            "   ",
            5
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 3)

        self.assertEqual(
            [error.message for error in errors],
            [
                "Transaction amount must be greater than zero.",
                "Category cannot be empty.",
                "Description cannot be empty."
            ]
        )

        self.assertTrue(
            all(error.line == 5 for error in errors)
        )

    def test_multiple_semantic_errors(self):
        program = self.program(
            SpendStmt(self.number(0), "Food", "Lunch", 1),
            EarnStmt(self.number(100), "", 2),
            BudgetStmt(self.number(-100), "Food", 3)
        )

        errors = self.analyzer.analyze(program)

        self.assertEqual(len(errors), 3)

    # =========================
    # Diagnostic validation
    # =========================

    def test_semantic_error_severity_and_category(self):
        statement = SpendStmt(
            self.number(0),
            "Food",
            "Lunch",
            1
        )

        errors = self.analyze_statement(statement)

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].severity, Severity.ERROR)
        self.assertEqual(errors[0].category, Category.SEMANTIC)

    # =========================
    # Multiple valid statements
    # =========================

    def test_multiple_valid_statements(self):
        program = self.program(
            EarnStmt(self.number(10000000), "Salary", 1),
            BudgetStmt(self.number(3000000), "Food", 2),
            SpendStmt(self.number(50000), "Food", "Lunch", 3),
            ShowStmt(ShowType.BALANCE, 4)
        )

        errors = self.analyzer.analyze(program)

        self.assertEqual(errors, [])

    # =========================
    # Invalid input
    # =========================

    def test_analyze_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            analyze(None)

    def test_analyze_invalid_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            analyze("not a program")


if __name__ == "__main__":
    unittest.main()
