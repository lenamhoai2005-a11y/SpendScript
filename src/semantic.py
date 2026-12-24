from src.constants import MAX_AMOUNT

from src.ast_nodes import (
    Program,
    SpendStmt,
    EarnStmt,
    BudgetStmt,
    CheckBudgetStmt,
    ShowStmt,
)

from src.errors import semantic_error
from src.expression_evaluator import evaluate, EvaluationError
from src.text_utils import clean_text



class SemanticAnalyzer:

    def __init__(self):
        self.errors = []

    def analyze(self, program: Program):
        """
        Analyze a Program and return a list of semantic errors.
        """

        self.errors = []

        if not isinstance(program, Program):
            raise TypeError("analyze() expects a Program.")

        for statement in program.statements:
            self._analyze_statement(statement)

        return self.errors

    def _analyze_statement(self, statement):

        if isinstance(statement, SpendStmt):
            self._analyze_spend(statement)

        elif isinstance(statement, EarnStmt):
            self._analyze_earn(statement)

        elif isinstance(statement, BudgetStmt):
            self._analyze_budget(statement)

        elif isinstance(statement, CheckBudgetStmt):
            self._analyze_check_budget(statement)

        elif isinstance(statement, ShowStmt):
            pass

    def _evaluate_amount(self, expression, line, amount_type):
        """
        Evaluate an amount expression and validate its value.
        """

        try:
            amount = evaluate(expression)

        except EvaluationError as error:
            self.errors.append(
                semantic_error(
                    error.message,
                    error.line if error.line is not None else line
                )
            )
            return None

        if amount <= 0:
            self.errors.append(
                semantic_error(
                    f"{amount_type} amount must be greater than zero.",
                    line
                )
            )
            return None

        if amount > MAX_AMOUNT:
            self.errors.append(
                semantic_error(
                    f"{amount_type} amount must not exceed {MAX_AMOUNT}.",
                    line
                )
            )
            return None

        return amount

    def _analyze_spend(self, statement):

        self._evaluate_amount(
            statement.amount,
            statement.line,
            "Transaction"
        )

        if not clean_text(statement.category):
            self.errors.append(
                semantic_error(
                    "Category cannot be empty.",
                    statement.line
                )
            )

        if not clean_text(statement.description):
            self.errors.append(
                semantic_error(
                    "Description cannot be empty.",
                    statement.line
                )
            )

    def _analyze_earn(self, statement):

        self._evaluate_amount(
            statement.amount,
            statement.line,
            "Transaction"
        )

        if not clean_text(statement.source):
            self.errors.append(
                semantic_error(
                    "Income source cannot be empty.",
                    statement.line
                )
            )

    def _analyze_budget(self, statement):

        self._evaluate_amount(
            statement.amount,
            statement.line,
            "Budget"
        )

        if not clean_text(statement.category):
            self.errors.append(
                semantic_error(
                    "Category cannot be empty.",
                    statement.line
                )
            )

    def _analyze_check_budget(self, statement):

        if not clean_text(statement.category):
            self.errors.append(
                semantic_error(
                    "Category cannot be empty.",
                    statement.line
                )
            )


def analyze(program: Program):
    """
    Convenience function for semantic analysis.
    """

    analyzer = SemanticAnalyzer()
    return analyzer.analyze(program)
