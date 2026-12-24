
from enum import Enum
from dataclasses import dataclass
from typing import Optional


class Severity(Enum):
    ERROR = "Error"
    WARNING = "Warning"


class Category(Enum):
    LEXICAL = "Lexical"
    SYNTAX = "Syntax"
    SEMANTIC = "Semantic"
    BUDGET = "Budget"
    BALANCE = "Balance"


@dataclass(frozen=True)
class Diagnostic:
    severity: Severity
    category: Category
    message: str
    line: Optional[int] = None
    column: Optional[int] = None

    @property
    def is_error(self) -> bool:
        return self.severity is Severity.ERROR

    def __str__(self):
        if self.is_error:
            label = f"{self.category.value} Error"
        else:
            label = "Warning"

        location = ""

        if self.line is not None:
            location = f" (line {self.line}"

            if self.column is not None:
                location += f", column {self.column}"

            location += ")"

        return f"{label}{location}: {self.message}"


# Error factories

def lexical_error(message, line=None, column=None):
    return Diagnostic(
        Severity.ERROR,
        Category.LEXICAL,
        message,
        line,
        column
    )


def syntax_error(message, line=None, column=None):
    return Diagnostic(
        Severity.ERROR,
        Category.SYNTAX,
        message,
        line,
        column
    )


def semantic_error(message, line=None, column=None):
    return Diagnostic(
        Severity.ERROR,
        Category.SEMANTIC,
        message,
        line,
        column
    )


# Warning factories

def budget_warning(message, line=None, column=None):
    return Diagnostic(
        Severity.WARNING,
        Category.BUDGET,
        message,
        line,
        column
    )


def balance_warning(message, line=None, column=None):
    return Diagnostic(
        Severity.WARNING,
        Category.BALANCE,
        message,
        line,
        column
    )
