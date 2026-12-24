from dataclasses import dataclass, field
from enum import Enum


# =========================
# Base AST Nodes
# =========================

class Expr:
    """Base class for all expression nodes."""
    pass


class Stmt:
    """Base class for all statement nodes."""
    pass


# =========================
# Binary Operators
# =========================

class BinaryOp(Enum):
    ADD = "+"
    SUBTRACT = "-"
    MULTIPLY = "*"
    DIVIDE = "/"


# =========================
# Program Node
# =========================

@dataclass(frozen=True)
class Program:
    statements: tuple[Stmt, ...]


# =========================
# Expression Nodes
# =========================

@dataclass(frozen=True)
class NumberExpr(Expr):
    value: int
    line: int = field(compare=False)


@dataclass(frozen=True)
class BinaryExpr(Expr):
    left: Expr
    operator: BinaryOp
    right: Expr
    line: int = field(compare=False)


# =========================
# Statement Nodes
# =========================

@dataclass(frozen=True)
class SpendStmt(Stmt):
    amount: Expr
    category: str
    description: str
    line: int = field(compare=False)


@dataclass(frozen=True)
class EarnStmt(Stmt):
    amount: Expr
    source: str
    line: int = field(compare=False)


@dataclass(frozen=True)
class BudgetStmt(Stmt):
    amount: Expr
    category: str
    line: int = field(compare=False)


@dataclass(frozen=True)
class CheckBudgetStmt(Stmt):
    category: str
    line: int = field(compare=False)


# =========================
# Show Statement
# =========================

class ShowType(Enum):
    BALANCE = "balance"
    TRANSACTIONS = "transactions"
    TOTAL_EXPENSES = "total expenses"
    TOTAL_INCOME = "total income"


@dataclass(frozen=True)
class ShowStmt(Stmt):
    show_type: ShowType
    line: int = field(compare=False)
