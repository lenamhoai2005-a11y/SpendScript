
import argparse
import sys
from pathlib import Path

from src.constants import DEFAULT_DB_PATH
from src.database import Database
from src.runner import run_source


def configure_console():
    """Configure UTF-8 output for Windows consoles."""

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")


def main(argv=None):
    configure_console()

    parser = argparse.ArgumentParser(
        description="SpendScript Interpreter"
    )

    parser.add_argument(
        "file",
        help="Path to the SpendScript source file."
    )

    parser.add_argument(
        "--db",
        default=str(DEFAULT_DB_PATH),
        help="Path to the SQLite database."
    )

    args = parser.parse_args(argv)

    source_path = Path(args.file)

    # Read source file
    try:
        source = source_path.read_text(encoding="utf-8")

    except OSError as error:
        print(
            f"File Error: {error}",
            file=sys.stderr
        )
        return 1

    # Execute source
    try:
        with Database(args.db) as database:
            result = run_source(source, database)

    except Exception as error:
        print(
            f"Database Error: {error}",
            file=sys.stderr
        )
        return 1

    # Display results
    for kind, message in result.items:
        stream = sys.stderr if kind == "error" else sys.stdout
        print(message, file=stream)

    if not result.success:
        return 1

    print("\nExecution completed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
