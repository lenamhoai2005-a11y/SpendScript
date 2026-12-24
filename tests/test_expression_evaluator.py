
import unittest

from src.ast_nodes import NumberExpr, BinaryExpr, BinaryOp
from src.expression_evaluator import evaluate, EvaluationError


class TestExpressionEvaluator(unittest.TestCase):

    # Helper functions
    def number(self, value, line=1):
        return NumberExpr(value, line=line)

    def binary(self, left, operator, right, line=1):
        return BinaryExpr(left, operator, right, line=line)

    # Number
    def test_number(self):
        expr = self.number(100)

        self.assertEqual(evaluate(expr), 100)

    # Basic arithmetic
    def test_addition(self):
        expr = self.binary(
            self.number(10),
            BinaryOp.ADD,
            self.number(20)
        )

        self.assertEqual(evaluate(expr), 30)

    def test_subtraction(self):
        expr = self.binary(
            self.number(10),
            BinaryOp.SUBTRACT,
            self.number(20)
        )

        self.assertEqual(evaluate(expr), -10)

    def test_multiplication(self):
        expr = self.binary(
            self.number(10),
            BinaryOp.MULTIPLY,
            self.number(5)
        )

        self.assertEqual(evaluate(expr), 50)

    def test_division(self):
        expr = self.binary(
            self.number(100),
            BinaryOp.DIVIDE,
            self.number(2)
        )

        self.assertEqual(evaluate(expr), 50)

    # Operator precedence
    def test_multiplication_before_addition(self):
        # 10 + 20 * 2 = 50
        multiplication = self.binary(
            self.number(20),
            BinaryOp.MULTIPLY,
            self.number(2)
        )

        expr = self.binary(
            self.number(10),
            BinaryOp.ADD,
            multiplication
        )

        self.assertEqual(evaluate(expr), 50)

    # Nested expressions
    def test_nested_expression(self):
        # (10 + 20) * 2 = 60
        addition = self.binary(
            self.number(10),
            BinaryOp.ADD,
            self.number(20)
        )

        expr = self.binary(
            addition,
            BinaryOp.MULTIPLY,
            self.number(2)
        )

        self.assertEqual(evaluate(expr), 60)

    # Left associativity
    def test_left_associativity_subtraction(self):
        # (10 - 5) - 2 = 3
        first = self.binary(
            self.number(10),
            BinaryOp.SUBTRACT,
            self.number(5)
        )

        expr = self.binary(
            first,
            BinaryOp.SUBTRACT,
            self.number(2)
        )

        self.assertEqual(evaluate(expr), 3)

    def test_left_associativity_division(self):
        # (100 / 2) / 5 = 10
        first = self.binary(
            self.number(100),
            BinaryOp.DIVIDE,
            self.number(2)
        )

        expr = self.binary(
            first,
            BinaryOp.DIVIDE,
            self.number(5)
        )

        self.assertEqual(evaluate(expr), 10)

    # Division by zero
    def test_division_by_zero(self):
        expr = self.binary(
            self.number(100),
            BinaryOp.DIVIDE,
            self.number(0)
        )

        with self.assertRaises(EvaluationError) as ctx:
            evaluate(expr)

        self.assertEqual(
            ctx.exception.message,
            "Division by zero is not allowed."
        )

        self.assertEqual(ctx.exception.line, 1)

    def test_division_by_zero_from_expression(self):
        # 100 / (5 - 5)
        zero = self.binary(
            self.number(5),
            BinaryOp.SUBTRACT,
            self.number(5)
        )

        expr = self.binary(
            self.number(100),
            BinaryOp.DIVIDE,
            zero
        )

        with self.assertRaises(EvaluationError) as ctx:
            evaluate(expr)

        self.assertEqual(
            ctx.exception.message,
            "Division by zero is not allowed."
        )

    # Non-integer division
    def test_non_integer_division(self):
        expr = self.binary(
            self.number(100),
            BinaryOp.DIVIDE,
            self.number(3)
        )

        with self.assertRaises(EvaluationError) as ctx:
            evaluate(expr)

        self.assertEqual(
            ctx.exception.message,
            "Division result must be an integer."
        )

    def test_negative_exact_division(self):
        # (0 - 6) / 3 = -2
        minus_six = self.binary(
            self.number(0),
            BinaryOp.SUBTRACT,
            self.number(6)
        )

        expr = self.binary(
            minus_six,
            BinaryOp.DIVIDE,
            self.number(3)
        )

        self.assertEqual(evaluate(expr), -2)

    def test_negative_inexact_division(self):
        # (0 - 7) / 2 = -3.5 (not allowed)
        minus_seven = self.binary(
            self.number(0),
            BinaryOp.SUBTRACT,
            self.number(7)
        )

        expr = self.binary(
            minus_seven,
            BinaryOp.DIVIDE,
            self.number(2)
        )

        with self.assertRaises(EvaluationError):
            evaluate(expr)

    # Error line
    def test_error_line_comes_from_division_node(self):
        division = BinaryExpr(
            self.number(1),
            BinaryOp.DIVIDE,
            self.number(0),
            line=3
        )

        expr = BinaryExpr(
            self.number(1),
            BinaryOp.ADD,
            division,
            line=1
        )

        with self.assertRaises(EvaluationError) as ctx:
            evaluate(expr)

        self.assertEqual(ctx.exception.line, 3)

    # Large values
    def test_large_values_are_not_limited(self):
        # MAX_AMOUNT belongs to semantic.py, not evaluator.py
        expr = self.binary(
            self.number(2_000_000_000_000),
            BinaryOp.SUBTRACT,
            self.number(1_999_999_999_000)
        )

        self.assertEqual(evaluate(expr), 1_000)

    # Unsupported expression
    def test_unsupported_expression_type(self):
        with self.assertRaises(EvaluationError) as ctx:
            evaluate("not an expression")

        self.assertEqual(
            ctx.exception.message,
            "Unsupported expression type."
        )


if __name__ == "__main__":
    unittest.main()
