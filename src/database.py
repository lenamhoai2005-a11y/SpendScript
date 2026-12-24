
import sqlite3

from contextlib import contextmanager

from src.text_utils import clean_text, category_key
from src.constants import MAX_AMOUNT


class Database:

    def __init__(self, db_path):
        self.connection = sqlite3.connect(
            db_path,
            isolation_level=None
        )

        self.connection.row_factory = sqlite3.Row

        # Track nested transactions
        self._transaction_depth = 0

        self.create_tables()

    # =========================
    # Transaction Management
    # =========================

    @contextmanager
    def transaction(self):

        # Nested transaction: reuse the outer transaction
        if self._transaction_depth > 0:

            self._transaction_depth += 1

            try:
                yield
            finally:
                self._transaction_depth -= 1

            return

        # Start a new transaction
        self.connection.execute("BEGIN")
        self._transaction_depth = 1

        try:
            yield

            self.connection.execute("COMMIT")

        except BaseException:
            self.connection.execute("ROLLBACK")
            raise

        finally:
            self._transaction_depth = 0

    # =========================
    # Create Tables
    # =========================

    def create_tables(self):

        with self.transaction():

            self.connection.execute(f"""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    type TEXT NOT NULL
                        CHECK (type IN ('income', 'expense')),

                    amount INTEGER NOT NULL
                        CHECK (
                            amount > 0
                            AND amount <= {MAX_AMOUNT}
                        ),

                    category TEXT,
                    category_key TEXT,

                    description TEXT,
                    source TEXT,

                    created_at TEXT NOT NULL
                        DEFAULT (datetime('now', 'localtime')),

                    CHECK (
                        (
                            type = 'expense'
                            AND category IS NOT NULL
                            AND category_key IS NOT NULL
                            AND description IS NOT NULL
                            AND source IS NULL
                        )
                        OR
                        (
                            type = 'income'
                            AND category IS NULL
                            AND category_key IS NULL
                            AND description IS NULL
                            AND source IS NOT NULL
                        )
                    )
                )
            """)

            self.connection.execute(f"""
                CREATE TABLE IF NOT EXISTS budgets (
                    category_key TEXT PRIMARY KEY,

                    category TEXT NOT NULL,

                    amount INTEGER NOT NULL
                        CHECK (
                            amount > 0
                            AND amount <= {MAX_AMOUNT}
                        ),

                    updated_at TEXT NOT NULL
                        DEFAULT (datetime('now', 'localtime'))
                )
            """)

    # =========================
    # Reset Database
    # =========================

    def reset(self):

        with self.transaction():

            self.connection.execute("""
                DELETE FROM transactions
            """)

            self.connection.execute("""
                DELETE FROM budgets
            """)

            # Reset AUTOINCREMENT counter
            self.connection.execute("""
                DELETE FROM sqlite_sequence
                WHERE name = 'transactions'
            """)

    # =========================
    # Transaction Operations
    # =========================

    def add_expense(self, amount, category, description):

        self._validate_amount(amount)

        category = clean_text(category)
        description = clean_text(description)

        if not category:
            raise ValueError("Category cannot be empty.")

        if not description:
            raise ValueError("Description cannot be empty.")

        key = category_key(category)

        with self.transaction():

            cursor = self.connection.execute("""
                INSERT INTO transactions (
                    type,
                    amount,
                    category,
                    category_key,
                    description,
                    source
                )
                VALUES (?, ?, ?, ?, ?, NULL)
            """, (
                "expense",
                amount,
                category,
                key,
                description
            ))

            return cursor.lastrowid

    def add_income(self, amount, source):

        self._validate_amount(amount)

        source = clean_text(source)

        if not source:
            raise ValueError("Income source cannot be empty.")

        with self.transaction():

            cursor = self.connection.execute("""
                INSERT INTO transactions (
                    type,
                    amount,
                    category,
                    category_key,
                    description,
                    source
                )
                VALUES (?, ?, NULL, NULL, NULL, ?)
            """, (
                "income",
                amount,
                source
            ))

            return cursor.lastrowid

    def get_transactions(self):

        cursor = self.connection.execute("""
            SELECT *
            FROM transactions
            ORDER BY id ASC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # =========================
    # Budget Operations
    # =========================

    def set_budget(self, amount, category):

        self._validate_amount(amount)

        category = clean_text(category)

        if not category:
            raise ValueError("Category cannot be empty.")

        key = category_key(category)

        with self.transaction():

            self.connection.execute("""
                INSERT INTO budgets (
                    category_key,
                    category,
                    amount
                )
                VALUES (?, ?, ?)

                ON CONFLICT(category_key)
                DO UPDATE SET
                    amount = excluded.amount,
                    updated_at = datetime('now', 'localtime')
            """, (
                key,
                category,
                amount
            ))

    def get_budget(self, category):

        key = category_key(category)

        cursor = self.connection.execute("""
            SELECT *
            FROM budgets
            WHERE category_key = ?
        """, (key,))

        row = cursor.fetchone()

        return dict(row) if row else None

    def get_all_budgets(self):

        cursor = self.connection.execute("""
            SELECT *
            FROM budgets
            ORDER BY category ASC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # =========================
    # Financial Calculations
    # =========================

    def get_total_expenses(self):

        cursor = self.connection.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM transactions
            WHERE type = 'expense'
        """)

        return cursor.fetchone()[0]

    def get_total_income(self):

        cursor = self.connection.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM transactions
            WHERE type = 'income'
        """)

        return cursor.fetchone()[0]

    def get_balance(self):

        return (
            self.get_total_income()
            - self.get_total_expenses()
        )

    def get_total_expenses_by_category(self, category):

        key = category_key(category)

        cursor = self.connection.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM transactions
            WHERE type = 'expense'
            AND category_key = ?
        """, (key,))

        return cursor.fetchone()[0]

    def get_budget_status(self, category):

        budget = self.get_budget(category)

        if budget is None:
            return None

        total_spent = self.get_total_expenses_by_category(
            category
        )

        budget_amount = budget["amount"]

        return {
            "category": budget["category"],
            "budget": budget_amount,
            "total_spent": total_spent,
            "remaining": budget_amount - total_spent,
            "exceeded": max(
                0,
                total_spent - budget_amount
            )
        }

    # =========================
    # Validation
    # =========================

    @staticmethod
    def _validate_amount(amount):

        if isinstance(amount, bool) or not isinstance(amount, int):
            raise ValueError("Amount must be an integer.")

        if amount <= 0:
            raise ValueError(
                "Amount must be greater than zero."
            )

        if amount > MAX_AMOUNT:
            raise ValueError(
                f"Amount must not exceed {MAX_AMOUNT}."
            )

    # =========================
    # Close Database
    # =========================

    def close(self):
        self.connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
