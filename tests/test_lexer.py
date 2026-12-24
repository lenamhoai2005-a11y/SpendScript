
import unittest

from src.lexer import Lexer
from src.tokens import TokenType


class TestLexer(unittest.TestCase):

    def tokenize(self, source):
        lexer = Lexer(source)
        return lexer.scan_tokens()

    def test_keywords(self):
        source = (
            "spend earn for from note budget "
            "check show balance transactions "
            "total expenses income"
        )

        tokens, errors = self.tokenize(source)

        expected = [
            TokenType.SPEND,
            TokenType.EARN,
            TokenType.FOR,
            TokenType.FROM,
            TokenType.NOTE,
            TokenType.BUDGET,
            TokenType.CHECK,
            TokenType.SHOW,
            TokenType.BALANCE,
            TokenType.TRANSACTIONS,
            TokenType.TOTAL,
            TokenType.EXPENSES,
            TokenType.INCOME,
        ]

        actual = [
            token.type for token in tokens
            if token.type not in (
                TokenType.NEWLINE,
                TokenType.EOF
            )
        ]

        self.assertEqual(actual, expected)
        self.assertEqual(errors, [])

    def test_number_and_string(self):
        source = 'spend 50000 for "Food" note "Lunch"'

        tokens, errors = self.tokenize(source)

        self.assertEqual(tokens[1].type, TokenType.NUMBER)
        self.assertEqual(tokens[1].literal, 50000)

        self.assertEqual(tokens[3].type, TokenType.STRING)
        self.assertEqual(tokens[3].lexeme, '"Food"')
        self.assertEqual(tokens[3].literal, "Food")

        self.assertEqual(tokens[5].literal, "Lunch")
        self.assertEqual(errors, [])

    def test_operators(self):
        source = "10 + 20 - 5 * 2 / 3"

        tokens, errors = self.tokenize(source)

        expected = [
            TokenType.NUMBER,
            TokenType.PLUS,
            TokenType.NUMBER,
            TokenType.MINUS,
            TokenType.NUMBER,
            TokenType.STAR,
            TokenType.NUMBER,
            TokenType.SLASH,
            TokenType.NUMBER,
        ]

        actual = [
            token.type for token in tokens
            if token.type not in (
                TokenType.NEWLINE,
                TokenType.EOF
            )
        ]

        self.assertEqual(actual, expected)
        self.assertEqual(errors, [])

    def test_parentheses(self):
        tokens, errors = self.tokenize("(10 + 20)")

        self.assertEqual(tokens[0].type, TokenType.LPAREN)
        self.assertEqual(tokens[4].type, TokenType.RPAREN)
        self.assertEqual(errors, [])

    def test_comment(self):
        source = '# This is a comment\nspend 50000'

        tokens, errors = self.tokenize(source)

        self.assertEqual(tokens[0].type, TokenType.NEWLINE)
        self.assertEqual(tokens[1].type, TokenType.SPEND)
        self.assertEqual(errors, [])

    def test_unknown_word(self):
        tokens, errors = self.tokenize("unknown 50000")

        self.assertEqual(len(errors), 1)
        self.assertIn(
            "Unknown word 'unknown'",
            errors[0].message
        )

    def test_invalid_character(self):
        tokens, errors = self.tokenize("@")

        self.assertEqual(len(errors), 1)
        self.assertIn(
            "Invalid character '@'",
            errors[0].message
        )

    def test_unterminated_string(self):
        tokens, errors = self.tokenize('"Food')

        self.assertEqual(len(errors), 1)
        self.assertIn(
            "Unterminated string",
            errors[0].message
        )

    def test_newline_and_eof(self):
        tokens, errors = self.tokenize(
            'earn 10000 from "Salary"'
        )

        self.assertEqual(tokens[-2].type, TokenType.NEWLINE)
        self.assertEqual(tokens[-1].type, TokenType.EOF)
        self.assertEqual(errors, [])

    def test_line_and_column(self):
        source = '\n  @'

        tokens, errors = self.tokenize(source)

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].line, 2)
        self.assertEqual(errors[0].column, 3)

    def test_case_sensitive_keywords(self):
        tokens, errors = self.tokenize("SPEND")

        self.assertEqual(len(errors), 1)
        self.assertIn(
            "Unknown word 'SPEND'",
            errors[0].message
        )

    def test_number_too_large_for_python_conversion(self):
        source = "9" * 5000

        tokens, errors = self.tokenize(source)

        self.assertEqual(len(errors), 1)
        self.assertIn(
            "Number literal is too large",
            errors[0].message
        )


if __name__ == "__main__":
    unittest.main()
