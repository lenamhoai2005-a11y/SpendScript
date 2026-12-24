
from enum import Enum, auto
from dataclasses import dataclass
from typing import Any


class TokenType(Enum):
    # Keywords
    SPEND = auto()
    EARN = auto()
    FOR = auto()
    FROM = auto()
    NOTE = auto()
    BUDGET = auto()
    CHECK = auto()
    SHOW = auto()
    BALANCE = auto()
    TRANSACTIONS = auto()
    TOTAL = auto()
    EXPENSES = auto()
    INCOME = auto()

    # Literals
    NUMBER = auto()
    STRING = auto()

    # Arithmetic operators
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()

    # Parentheses
    LPAREN = auto()
    RPAREN = auto()

    # Special tokens
    NEWLINE = auto()
    EOF = auto()


# Mapping keywords to token types
KEYWORDS = {
    "spend": TokenType.SPEND,
    "earn": TokenType.EARN,
    "for": TokenType.FOR,
    "from": TokenType.FROM,
    "note": TokenType.NOTE,
    "budget": TokenType.BUDGET,
    "check": TokenType.CHECK,
    "show": TokenType.SHOW,
    "balance": TokenType.BALANCE,
    "transactions": TokenType.TRANSACTIONS,
    "total": TokenType.TOTAL,
    "expenses": TokenType.EXPENSES,
    "income": TokenType.INCOME,
}


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    literal: Any
    line: int
    column: int

    def __str__(self):
        return (
            f"Token({self.type.name}, "
            f"lexeme={self.lexeme!r}, "
            f"literal={self.literal!r}, "
            f"line={self.line}, "
            f"column={self.column})"
        )
