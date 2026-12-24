
from src.ast_nodes import (
    Program,
    SpendStmt,
    EarnStmt,
    BudgetStmt,
    CheckBudgetStmt,
    ShowStmt,
    ShowType,
)

from src.database import Database
from src.expression_evaluator import evaluate
from src.errors import budget_warning, balance_warning
from src.text_utils import clean_text


class Interpreter:

    def __init__(self, database: Database):
        self.database = database
        self.outputs = []
        self.warnings = []

    # ==========================================
    # Execute Program
    # ==========================================

    def execute(self, program: Program):
        """
        Execute a semantically valid Program AST.

        Returns:
            outputs: Results and warnings in execution order.
            warnings: A separate list of warnings.
        """

        if not isinstance(program, Program):
            raise TypeError("execute() expects a Program.")

        self.outputs = []
        self.warnings = []

        with self.database.transaction():

            for statement in program.statements:
                self._execute_statement(statement)

        return self.outputs, self.warnings

    # ==========================================
    # Statement Dispatcher
    # ==========================================

    def _execute_statement(self, statement):

        if isinstance(statement, SpendStmt):
            self._execute_spend(statement)

        elif isinstance(statement, EarnStmt):
            self._execute_earn(statement)

        elif isinstance(statement, BudgetStmt):
            self._execute_budget(statement)

        elif isinstance(statement, CheckBudgetStmt):
            self._execute_check_budget(statement)

        elif isinstance(statement, ShowStmt):
            self._execute_show(statement)

        else:
            raise TypeError(
                f"Unsupported statement type: "
                f"{type(statement).__name__}"
            )

    # ==========================================
    # Warning Management
    # ==========================================

    def _add_warning(self, warning):

        self.warnings.append(warning)

        self.outputs.append({
            "type": "warning",
            "diagnostic": warning
        })

    # ==========================================
    # Spend Statement
    # ==========================================

    def _execute_spend(self, statement):

        amount = evaluate(statement.amount)

        category = clean_text(statement.category)
        description = clean_text(statement.description)

        transaction_id = self.database.add_expense(
            amount,
            category,
            description
        )

        self.outputs.append({
            "type": "expense",
            "id": transaction_id,
            "amount": amount,
            "category": category,
            "description": description,
        })

        # Check category budget.
        status = self.database.get_budget_status(category)

        if status is not None and status["exceeded"] > 0:

            self._add_warning(
                budget_warning(
                    (
                        f"Budget exceeded for {status['category']}.\n"
                        f"Budget: {status['budget']}\n"
                        f"Total spent: {status['total_spent']}\n"
                        f"Exceeded: {status['exceeded']}"
                    ),
                    statement.line
                )
            )

        # Check account balance.
        balance = self.database.get_balance()

        if balance < 0:

            self._add_warning(
                balance_warning(
                    (
                        f"Insufficient balance.\n"
                        f"Current balance: {balance}"
                    ),
                    statement.line
                )
            )

    # ==========================================
    # Earn Statement
    # ==========================================

    def _execute_earn(self, statement):

        amount = evaluate(statement.amount)
        source = clean_text(statement.source)

        transaction_id = self.database.add_income(
            amount,
            source
        )

        self.outputs.append({
            "type": "income",
            "id": transaction_id,
            "amount": amount,
            "source": source,
        })

    # ==========================================
    # Budget Statement
    # ==========================================

    def _execute_budget(self, statement):

        amount = evaluate(statement.amount)
        category = clean_text(statement.category)

        self.database.set_budget(
            amount,
            category
        )

        self.outputs.append({
            "type": "budget",
            "amount": amount,
            "category": category,
        })

    # ==========================================
    # Check Budget Statement
    # ==========================================

    def _execute_check_budget(self, statement):

        category = clean_text(statement.category)

        status = self.database.get_budget_status(category)

        if status is None:

            self.outputs.append({
                "type": "budget_status",
                "category": category,
                "message": (
                    f"No budget set for '{category}'."
                ),
            })

            return

        self.outputs.append({
            "type": "budget_status",
            "category": status["category"],
            "budget": status["budget"],
            "total_spent": status["total_spent"],
            "remaining": status["remaining"],
            "exceeded": status["exceeded"],
        })

    # ==========================================
    # Show Statements
    # ==========================================

    def _execute_show(self, statement):

        if statement.show_type == ShowType.BALANCE:

            self.outputs.append({
                "type": "balance",
                "value": self.database.get_balance(),
            })

        elif statement.show_type == ShowType.TRANSACTIONS:

            self.outputs.append({
                "type": "transactions",
                "value": self.database.get_transactions(),
            })

        elif statement.show_type == ShowType.TOTAL_EXPENSES:

            self.outputs.append({
                "type": "total_expenses",
                "value": self.database.get_total_expenses(),
            })

        elif statement.show_type == ShowType.TOTAL_INCOME:

            self.outputs.append({
                "type": "total_income",
                "value": self.database.get_total_income(),
            })

        else:
            raise TypeError(
                f"Unsupported show type: {statement.show_type}"
            )
