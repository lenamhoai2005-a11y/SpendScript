
from src.tokens import TokenType
from src.errors import syntax_error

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


class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.errors = []

    # ==================================
    # 1. Helper Methods
    # ==================================

    def _peek(self):
        return self.tokens[self.current]

    def _previous(self):
        return self.tokens[self.current - 1]

    def _is_at_end(self):
        return self._peek().type == TokenType.EOF

    def _advance(self):
        if not self._is_at_end():
            self.current += 1

        return self._previous()

    def _check(self, token_type):
        if self._is_at_end():
            return token_type == TokenType.EOF

        return self._peek().type == token_type

    def _match(self, *token_types):
        for token_type in token_types:
            if self._check(token_type):
                self._advance()
                return True

        return False

    def _error(self, token, message):
        self.errors.append(
            syntax_error(
                message,
                token.line,
                token.column
            )
        )

    def _consume(self, token_type, message):
        if self._check(token_type):
            return self._advance()

        self._error(self._peek(), message)
        return None

    def _synchronize(self):
        """
        Skip the remaining tokens of the current statement.
        Stop at NEWLINE or EOF.
        """

        while (
            not self._check(TokenType.NEWLINE)
            and not self._is_at_end()
        ):
            self._advance()

    # ==================================
    # 2. Parse Entire Program
    # ==================================

    def parse(self):
        statements = []

        while not self._is_at_end():

            # Ignore blank lines
            if self._match(TokenType.NEWLINE):
                continue

            statement = self._statement()

            if statement is None:
                # The error has already been recorded
                # inside the statement parsing method.
                self._synchronize()

            else:
                statements.append(statement)

                # Check for unexpected tokens after
                # a successfully parsed statement.
                if (
                    not self._check(TokenType.NEWLINE)
                    and not self._is_at_end()
                ):
                    token = self._peek()

                    self._error(
                        token,
                        f"Unexpected token '{token.lexeme}' after statement."
                    )

                    self._synchronize()

            # Move to the next statement
            self._match(TokenType.NEWLINE)

        # Do not return a partial AST if errors exist
        if self.errors:
            return None, self.errors

        return Program(tuple(statements)), self.errors

    # ==================================
    # 3. Statement Parser
    # ==================================

    def _statement(self):

        if self._match(TokenType.SPEND):
            return self._spend_statement()

        if self._match(TokenType.EARN):
            return self._earn_statement()

        if self._match(TokenType.BUDGET):
            return self._budget_statement()

        if self._match(TokenType.CHECK):
            return self._check_statement()

        if self._match(TokenType.SHOW):
            return self._show_statement()

        token = self._peek()

        self._error(
            token,
            "Expected a statement."
        )

        return None

    # ==================================
    # 4. Spend Statement
    # ==================================

    def _spend_statement(self):
        start_line = self._previous().line

        amount = self._expression()

        if amount is None:
            return None

        if self._consume(
            TokenType.FOR,
            "Expected keyword 'for'."
        ) is None:
            return None

        category = self._consume(
            TokenType.STRING,
            "Expected a string after 'for'."
        )

        if category is None:
            return None

        if self._consume(
            TokenType.NOTE,
            "Expected keyword 'note'."
        ) is None:
            return None

        description = self._consume(
            TokenType.STRING,
            "Expected a string after 'note'."
        )

        if description is None:
            return None

        return SpendStmt(
            amount,
            category.literal,
            description.literal,
            start_line
        )

    # ==================================
    # 5. Earn Statement
    # ==================================

    def _earn_statement(self):
        start_line = self._previous().line

        amount = self._expression()

        if amount is None:
            return None

        if self._consume(
            TokenType.FROM,
            "Expected keyword 'from'."
        ) is None:
            return None

        source = self._consume(
            TokenType.STRING,
            "Expected a string after 'from'."
        )

        if source is None:
            return None

        return EarnStmt(
            amount,
            source.literal,
            start_line
        )

    # ==================================
    # 6. Budget Statement
    # ==================================

    def _budget_statement(self):
        start_line = self._previous().line

        amount = self._expression()

        if amount is None:
            return None

        if self._consume(
            TokenType.FOR,
            "Expected keyword 'for'."
        ) is None:
            return None

        category = self._consume(
            TokenType.STRING,
            "Expected a string after 'for'."
        )

        if category is None:
            return None

        return BudgetStmt(
            amount,
            category.literal,
            start_line
        )

    # ==================================
    # 7. Check Budget Statement
    # ==================================

    def _check_statement(self):
        start_line = self._previous().line

        if self._consume(
            TokenType.BUDGET,
            "Expected keyword 'budget' after 'check'."
        ) is None:
            return None

        category = self._consume(
            TokenType.STRING,
            "Expected a string after 'check budget'."
        )

        if category is None:
            return None

        return CheckBudgetStmt(
            category.literal,
            start_line
        )

    # ==================================
    # 8. Show Statement
    # ==================================

    def _show_statement(self):
        start_line = self._previous().line

        if self._match(TokenType.BALANCE):
            show_type = ShowType.BALANCE

        elif self._match(TokenType.TRANSACTIONS):
            show_type = ShowType.TRANSACTIONS

        elif self._match(TokenType.TOTAL):

            if self._match(TokenType.EXPENSES):
                show_type = ShowType.TOTAL_EXPENSES

            elif self._match(TokenType.INCOME):
                show_type = ShowType.TOTAL_INCOME

            else:
                self._error(
                    self._peek(),
                    "Expected keyword 'expenses' or 'income' after 'total'."
                )
                return None

        else:
            self._error(
                self._peek(),
                "Expected 'balance', 'transactions' or 'total' after 'show'."
            )
            return None

        return ShowStmt(
            show_type,
            start_line
        )

    # ==================================
    # 9. Standalone Expression Parser
    # ==================================

    def parse_expression(self):
        """
        Parse one standalone arithmetic expression.
        Used mainly for expression tests.

        The expression must end at NEWLINE or EOF.
        Statement parsing uses _expression() directly.
        """

        expr = self._expression()

        if expr is None:
            return None

        if (
            not self._check(TokenType.NEWLINE)
            and not self._check(TokenType.EOF)
        ):
            token = self._peek()

            self._error(
                token,
                f"Unexpected token '{token.lexeme}' after expression."
            )

            return None

        return expr

    # ==================================
    # 10. Expression Parser
    # ==================================

    # expression = term, { (PLUS | MINUS), term }

    def _expression(self):
        expr = self._term()

        if expr is None:
            return None

        while self._match(
            TokenType.PLUS,
            TokenType.MINUS
        ):
            operator_token = self._previous()

            right = self._term()

            if right is None:
                return None

            operator = (
                BinaryOp.ADD
                if operator_token.type == TokenType.PLUS
                else BinaryOp.SUBTRACT
            )

            expr = BinaryExpr(
                expr,
                operator,
                right,
                operator_token.line
            )

        return expr

    # term = factor, { (STAR | SLASH), factor }

    def _term(self):
        expr = self._factor()

        if expr is None:
            return None

        while self._match(
            TokenType.STAR,
            TokenType.SLASH
        ):
            operator_token = self._previous()

            right = self._factor()

            if right is None:
                return None

            operator = (
                BinaryOp.MULTIPLY
                if operator_token.type == TokenType.STAR
                else BinaryOp.DIVIDE
            )

            expr = BinaryExpr(
                expr,
                operator,
                right,
                operator_token.line
            )

        return expr

    # factor = NUMBER | LPAREN, expression, RPAREN

    def _factor(self):

        if self._match(TokenType.NUMBER):
            token = self._previous()

            return NumberExpr(
                token.literal,
                token.line
            )

        if self._match(TokenType.LPAREN):
            expr = self._expression()

            if expr is None:
                return None

            if self._consume(
                TokenType.RPAREN,
                "Expected ')' after expression."
            ) is None:
                return None

            return expr

        self._error(
            self._peek(),
            "Expected a number or '('."
        )

        return None
