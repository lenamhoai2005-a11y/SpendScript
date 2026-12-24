
import unittest
import tempfile
import os
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from unittest.mock import patch

from src.main import main


class TestMain(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.source_path = os.path.join(
            self.temp_dir.name,
            "sample.spend"
        )

        self.db_path = os.path.join(
            self.temp_dir.name,
            "test.db"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_source(self, source):
        with open(
            self.source_path,
            "w",
            encoding="utf-8"
        ) as file:
            file.write(source.lstrip("\n"))

    def run_main(self, args):
        stdout = StringIO()
        stderr = StringIO()

        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = main(args)

        return exit_code, stdout.getvalue(), stderr.getvalue()

    # ==========================================
    # 1. Successful execution
    # ==========================================

    def test_successful_execution(self):
        self.write_source(
            """
earn 10000000 from "Salary"
spend 330000 for "Food" note "Shopping"
show balance
show total expenses
show total income
"""
        )

        exit_code, stdout, stderr = self.run_main([
            self.source_path,
            "--db",
            self.db_path
        ])

        self.assertEqual(exit_code, 0)

        self.assertIn(
            "Current balance: 9670000",
            stdout
        )

        self.assertIn(
            "Total expenses: 330000",
            stdout
        )

        self.assertIn(
            "Total income: 10000000",
            stdout
        )

        self.assertIn(
            "Execution completed successfully.",
            stdout
        )

        self.assertEqual(stderr, "")

    # ==========================================
    # 2. Source file does not exist
    # ==========================================

    def test_file_not_found(self):
        missing_path = os.path.join(
            self.temp_dir.name,
            "missing.spend"
        )

        exit_code, stdout, stderr = self.run_main([
            missing_path,
            "--db",
            self.db_path
        ])

        self.assertEqual(exit_code, 1)

        self.assertIn(
            "File Error:",
            stderr
        )

        self.assertEqual(stdout, "")

    # ==========================================
    # 3. Syntax error
    # ==========================================

    def test_syntax_error(self):
        self.write_source(
            """
spend 50000 "Food" note "Lunch"
"""
        )

        exit_code, stdout, stderr = self.run_main([
            self.source_path,
            "--db",
            self.db_path
        ])

        self.assertEqual(exit_code, 1)

        self.assertIn(
            "Syntax Error",
            stderr
        )

        self.assertNotIn(
            "Execution completed successfully.",
            stdout
        )

    # ==========================================
    # 4. Warning output
    # ==========================================

    def test_warning_output(self):
        self.write_source(
            """
earn 100000 from "Salary"
spend 200000 for "Food" note "Shopping"
"""
        )

        exit_code, stdout, stderr = self.run_main([
            self.source_path,
            "--db",
            self.db_path
        ])

        self.assertEqual(exit_code, 0)

        self.assertIn(
            "Insufficient balance.",
            stdout
        )

        self.assertEqual(stderr, "")

        self.assertIn(
            "Execution completed successfully.",
            stdout
        )

    # ==========================================
    # 5. Warning is not duplicated
    # ==========================================

    def test_warning_prefix_is_not_duplicated(self):
        self.write_source(
            """
earn 100000 from "Salary"
spend 200000 for "Food" note "Shopping"
"""
        )

        exit_code, stdout, stderr = self.run_main([
            self.source_path,
            "--db",
            self.db_path
        ])

        self.assertEqual(exit_code, 0)

        warning_lines = [
            line for line in stdout.splitlines()
            if "Insufficient balance." in line
        ]

        self.assertEqual(len(warning_lines), 1)

        self.assertTrue(
            warning_lines[0].startswith("Warning (line 2):")
        )

        self.assertNotIn(
            "Warning: Warning",
            stdout
        )

    # ==========================================
    # 6. Database initialization error
    # ==========================================

    def test_database_initialization_error(self):
        self.write_source(
            """
earn 100000 from "Salary"
"""
        )

        with patch(
            "src.main.Database",
            side_effect=RuntimeError("Database initialization failed")
        ):
            exit_code, stdout, stderr = self.run_main([
                self.source_path,
                "--db",
                self.db_path
            ])

        self.assertEqual(exit_code, 1)

        self.assertIn(
            "Database Error: Database initialization failed",
            stderr
        )

        self.assertEqual(stdout, "")


if __name__ == "__main__":
    unittest.main()
