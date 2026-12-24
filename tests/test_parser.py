
import unittest
from pathlib import Path

from src.lexer import Lexer
from src.parser import Parser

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


class TestParser(unittest.TestCase):

    # ==================================
    # Helper Methods
    # ==================================

    def tokenize(self, source):
        lexer = Lexer(source)
        tokens, errors = lexer.scan_tokens()

        self.assertEqual(
            len(errors),
            0,
            f"Lexer errors: {errors}"
        )

        return tokens

    def parse_expression(self, source):
        tokens = self.tokenize(source)
        parser = Parser(tokens)

        expr = parser.parse_expression()

        self.assertEqual(
            len(parser.errors),
            0,
            f"Parser errors: {parser.errors}"
        )

        self.assertIsNotNone(expr)

        return expr

    def parse_program(self, source):
        tokens = self.tokenize(source)
        parser = Parser(tokens)

        return parser.parse()

    # ==================================
    # 1. Arithmetic Expression Tests
    # ==================================

    def test_number_expression(self):
        expr = self.parse_expression("50000")

        self.assertEqual(
            expr,
            NumberExpr(50000, 1)
        )

    def test_addition(self):
        expr = self.parse_expression("10 + 20")

        expected = BinaryExpr(
            NumberExpr(10, 1),
            BinaryOp.ADD,
            NumberExpr(20, 1),
            1
        )

        self.assertEqual(expr, expected)

    def test_subtraction(self):
        expr = self.parse_expression("10 - 5")

        expected = BinaryExpr(
            NumberExpr(10, 1),
            BinaryOp.SUBTRACT,
            NumberExpr(5, 1),
            1
        )

        self.assertEqual(expr, expected)

    def test_multiplication(self):
        expr = self.parse_expression("10 * 2")

        expected = BinaryExpr(
            NumberExpr(10, 1),
            BinaryOp.MULTIPLY,
            NumberExpr(2, 1),
            1
        )

        self.assertEqual(expr, expected)

    def test_division(self):
        expr = self.parse_expression("20 / 5")

        expected = BinaryExpr(
            NumberExpr(20, 1),
            BinaryOp.DIVIDE,
            NumberExpr(5, 1),
            1
        )

        self.assertEqual(expr, expected)

    # ==================================
    # 2. Operator Precedence Tests
    # ==================================

    def test_multiplication_before_addition(self):
        expr = self.parse_expression("1 + 2 * 3")

        expected = BinaryExpr(
            NumberExpr(1, 1),
            BinaryOp.ADD,
            BinaryExpr(
                NumberExpr(2, 1),
                BinaryOp.MULTIPLY,
                NumberExpr(3, 1),
                1
            ),
            1
        )

        self.assertEqual(expr, expected)

    def test_left_associativity_subtraction(self):
        expr = self.parse_expression("10 - 5 - 2")

        expected = BinaryExpr(
            BinaryExpr(
                NumberExpr(10, 1),
                BinaryOp.SUBTRACT,
                NumberExpr(5, 1),
                1
            ),
            BinaryOp.SUBTRACT,
            NumberExpr(2, 1),
            1
        )

        self.assertEqual(expr, expected)

    def test_left_associativity_division(self):
        expr = self.parse_expression("10 / 2 / 5")

        expected = BinaryExpr(
            BinaryExpr(
                NumberExpr(10, 1),
                BinaryOp.DIVIDE,
                NumberExpr(2, 1),
                1
            ),
            BinaryOp.DIVIDE,
            NumberExpr(5, 1),
            1
        )

        self.assertEqual(expr, expected)

    def test_parentheses(self):
        expr = self.parse_expression("(1 + 2) * 3")

        expected = BinaryExpr(
            BinaryExpr(
                NumberExpr(1, 1),
                BinaryOp.ADD,
                NumberExpr(2, 1),
                1
            ),
            BinaryOp.MULTIPLY,
            NumberExpr(3, 1),
            1
        )

        self.assertEqual(expr, expected)

    def test_nested_parentheses(self):
        expr = self.parse_expression("((1 + 2) * (3 + 4))")

        self.assertIsInstance(expr, BinaryExpr)
        self.assertEqual(expr.operator, BinaryOp.MULTIPLY)
        self.assertIsInstance(expr.left, BinaryExpr)
        self.assertIsInstance(expr.right, BinaryExpr)

    def test_mixed_operator_precedence(self):
        expr = self.parse_expression("1 + 2 * 3 - 4 / 2")

        expected = BinaryExpr(
            BinaryExpr(
                NumberExpr(1, 1),
                BinaryOp.ADD,
                BinaryExpr(
                    NumberExpr(2, 1),
                    BinaryOp.MULTIPLY,
                    NumberExpr(3, 1),
                    1
                ),
                1
            ),
            BinaryOp.SUBTRACT,
            BinaryExpr(
                NumberExpr(4, 1),
                BinaryOp.DIVIDE,
                NumberExpr(2, 1),
                1
            ),
            1
        )

        self.assertEqual(expr, expected)

    # ==================================
    # 3. Statement Tests
    # ==================================

    def test_spend_statement(self):
        source = 'spend 50000 for "Food" note "Lunch"'

        program, errors = self.parse_program(source)

        self.assertEqual(errors, [])
        self.assertIsInstance(program, Program)
        self.assertEqual(len(program.statements), 1)

        statement = program.statements[0]

        self.assertIsInstance(statement, SpendStmt)
        self.assertEqual(statement.amount, NumberExpr(50000, 1))
        self.assertEqual(statement.category, "Food")
        self.assertEqual(statement.description, "Lunch")

    def test_earn_statement(self):
        source = 'earn 10000000 from "Salary"'

        program, errors = self.parse_program(source)

        self.assertEqual(errors, [])
        self.assertIsInstance(program.statements[0], EarnStmt)

        statement = program.statements[0]

        self.assertEqual(
            statement.amount,
            NumberExpr(10000000, 1)
        )
        self.assertEqual(statement.source, "Salary")

    def test_budget_statement(self):
        source = 'budget 3000000 for "Food"'

        program, errors = self.parse_program(source)

        self.assertEqual(errors, [])
        self.assertIsInstance(program.statements[0], BudgetStmt)

        statement = program.statements[0]

        self.assertEqual(
            statement.amount,
            NumberExpr(3000000, 1)
        )
        self.assertEqual(statement.category, "Food")

    def test_check_budget_statement(self):
        source = 'check budget "Food"'

        program, errors = self.parse_program(source)

        self.assertEqual(errors, [])
        self.assertIsInstance(
            program.statements[0],
            CheckBudgetStmt
        )

        self.assertEqual(
            program.statements[0].category,
            "Food"
        )

    def test_show_balance(self):
        program, errors = self.parse_program("show balance")

        self.assertEqual(errors, [])
        self.assertIsInstance(program.statements[0], ShowStmt)

        self.assertEqual(
            program.statements[0].show_type,
            ShowType.BALANCE
        )

    def test_show_transactions(self):
        program, errors = self.parse_program("show transactions")

        self.assertEqual(errors, [])

        self.assertEqual(
            program.statements[0].show_type,
            ShowType.TRANSACTIONS
        )

    def test_show_total_expenses(self):
        program, errors = self.parse_program("show total expenses")

        self.assertEqual(errors, [])

        self.assertEqual(
            program.statements[0].show_type,
            ShowType.TOTAL_EXPENSES
        )

    def test_show_total_income(self):
        program, errors = self.parse_program("show total income")

        self.assertEqual(errors, [])

        self.assertEqual(
            program.statements[0].show_type,
            ShowType.TOTAL_INCOME
        )

    # ==================================
    # 4. Multiple Statement Tests
    # ==================================

    def test_multiple_statements(self):
        source = (
            'earn 10000000 from "Salary"\n'
            'budget 3000000 for "Food"\n'
            'spend 50000 for "Food" note "Lunch"\n'
            'check budget "Food"\n'
            'show balance\n'
        )

        program, errors = self.parse_program(source)

        self.assertEqual(errors, [])
        self.assertIsInstance(program, Program)
        self.assertEqual(len(program.statements), 5)

    def test_arithmetic_expression_in_statement(self):
        source = 'spend 25000 * 2 for "Food" note "Dinner"'

        program, errors = self.parse_program(source)

        self.assertEqual(errors, [])

        statement = program.statements[0]

        expected_amount = BinaryExpr(
            NumberExpr(25000, 1),
            BinaryOp.MULTIPLY,
            NumberExpr(2, 1),
            1
        )

        self.assertEqual(statement.amount, expected_amount)

    # ==================================
    # 5. Syntax Error Tests
    # ==================================

    def test_missing_right_parenthesis(self):
        source = 'spend (50000 + 20000 for "Food" note "Lunch"'

        program, errors = self.parse_program(source)

        self.assertIsNone(program)
        self.assertEqual(len(errors), 1)

        self.assertIn("Expected ')'", errors[0].message)

    def test_missing_for_keyword(self):
        source = 'spend 50000 "Food" note "Lunch"'

        program, errors = self.parse_program(source)

        self.assertIsNone(program)
        self.assertEqual(len(errors), 1)

        self.assertEqual(
            errors[0].message,
            "Expected keyword 'for'."
        )

    def test_missing_note_keyword(self):
        source = 'spend 50000 for "Food" "Lunch"'

        program, errors = self.parse_program(source)

        self.assertIsNone(program)
        self.assertEqual(len(errors), 1)

        self.assertEqual(
            errors[0].message,
            "Expected keyword 'note'."
        )

    def test_unexpected_token_after_statement(self):
        program, errors = self.parse_program("show balance 5")

        self.assertIsNone(program)
        self.assertEqual(len(errors), 1)

        self.assertIn(
            "Unexpected token '5'",
            errors[0].message
        )

    def test_unexpected_token_in_expression(self):
        tokens = self.tokenize("1 2")
        parser = Parser(tokens)

        expr = parser.parse_expression()

        self.assertIsNone(expr)
        self.assertEqual(len(parser.errors), 1)

        self.assertIn(
            "Unexpected token '2'",
            parser.errors[0].message
        )

    def test_invalid_expression(self):
        source = 'spend 50000 + for "Food" note "Lunch"'

        program, errors = self.parse_program(source)

        self.assertIsNone(program)
        self.assertEqual(len(errors), 1)

    def test_syntax_error_messages(self):
        cases = [
            (
                'earn 100 "Salary"',
                "Expected keyword 'from'."
            ),
            (
                'budget 100 "Food"',
                "Expected keyword 'for'."
            ),
            (
                'check "Food"',
                "Expected keyword 'budget' after 'check'."
            ),
            (
                'show',
                "Expected 'balance', 'transactions' or 'total' after 'show'."
            ),
            (
                'show total',
                "Expected keyword 'expenses' or 'income' after 'total'."
            ),
            (
                '50000',
                "Expected a statement."
            ),
            (
                'spend 5 for',
                "Expected a string after 'for'."
            ),
        ]

        for source, expected_message in cases:
            with self.subTest(source=source):
                program, errors = self.parse_program(source)

                self.assertIsNone(program)
                self.assertEqual(len(errors), 1)
                self.assertEqual(
                    errors[0].message,
                    expected_message
                )

    # ==================================
    # 6. Error Recovery Tests
    # ==================================

    def test_multiple_errors_on_different_lines(self):
        source = (
            'spend 50000 "Food" note "Lunch"\n'
            'budget 3000000 "Food"\n'
        )

        program, errors = self.parse_program(source)

        self.assertIsNone(program)
        self.assertEqual(len(errors), 2)

        self.assertEqual(errors[0].line, 1)
        self.assertEqual(errors[1].line, 2)

    def test_error_does_not_stop_parsing_next_line(self):
        source = (
            'budget 3000000 "Food"\n'
            'show balance\n'
            'check "Food"\n'
        )

        program, errors = self.parse_program(source)

        self.assertIsNone(program)
        self.assertEqual(len(errors), 2)

        self.assertEqual(errors[0].line, 1)
        self.assertEqual(errors[1].line, 3)

    # ==================================
    # 7. Line Number Tests
    # ==================================

    def test_statement_line_numbers(self):
        source = (
            '\n'
            '\n'
            'show balance\n'
            'budget 1 for "A"'
        )

        program, errors = self.parse_program(source)

        self.assertEqual(errors, [])
        self.assertIsInstance(program, Program)

        self.assertEqual(
            program.statements[0].line,
            3
        )

        self.assertEqual(
            program.statements[1].line,
            4
        )

    # ==================================
    # 8. Semantic Separation Tests
    # ==================================

    def test_parser_does_not_check_semantics(self):
        source = 'spend 0 for "Food" note ""'

        program, errors = self.parse_program(source)

        self.assertEqual(errors, [])
        self.assertIsInstance(program, Program)

        statement = program.statements[0]

        self.assertEqual(
            statement.amount,
            NumberExpr(0, 1)
        )

        self.assertEqual(statement.category, "Food")
        self.assertEqual(statement.description, "")

    def test_parser_accepts_division_by_zero_syntax(self):
        source = 'spend 100 / 0 for "Food" note "Lunch"'

        program, errors = self.parse_program(source)

        self.assertEqual(errors, [])
        self.assertIsInstance(program, Program)

    # ==================================
    # 9. Empty Program Tests
    # ==================================

    def test_empty_program(self):
        program, errors = self.parse_program("")

        self.assertEqual(errors, [])
        self.assertEqual(program, Program(()))

    def test_blank_lines(self):
        program, errors = self.parse_program("\n\n\n")

        self.assertEqual(errors, [])
        self.assertEqual(program, Program(()))

    def test_comment_only_program(self):
        source = (
            '# This is a comment\n'
            '# Another comment'
        )

        program, errors = self.parse_program(source)

        self.assertEqual(errors, [])
        self.assertEqual(program, Program(()))

    # ==================================
    # 10. Sample Program Integration Test
    # ==================================

    def test_sample_program(self):
        sample_path = (
            Path(__file__).resolve().parent.parent
            / "examples"
            / "sample.spend"
        )

        source = sample_path.read_text(encoding="utf-8")

        program, errors = self.parse_program(source)

        self.assertEqual(
            errors,
            [],
            f"Parser errors: {errors}"
        )

        self.assertIsInstance(program, Program)

        self.assertEqual(
            len(program.statements),
            11,
            "sample.spend must contain exactly 11 statements."
        )


if __name__ == "__main__":
    unittest.main()
