# SpendScript

**SpendScript** is a Personal Finance Programming Language developed as a group project for the Principles of Programming Languages (PPL) course at Ho Chi Minh City International University.

SpendScript allows users to record income and expenses, manage budgets, and view financial information using simple programming statements. It provides both a command-line interpreter and a graphical user interface (GUI).

## Features

- Record income and expenses.
- Set and check budgets by category.
- Evaluate arithmetic expressions.
- Display current balance.
- View transaction history.
- Calculate total income and expenses.
- Store financial data using SQLite.
- Provide a graphical user interface using CustomTkinter.
- Detect lexical, syntax, and semantic errors with line numbers.
- Display warnings when a budget is exceeded or the balance becomes negative.

## Project Structure

```text
SpendScript/
├── docs/
│   └── language_spec.md
├── examples/
│   └── sample.spend
├── src/
│   ├── __init__.py
│   ├── ast_nodes.py
│   ├── constants.py
│   ├── database.py
│   ├── errors.py
│   ├── expression_evaluator.py
│   ├── formatter.py
│   ├── gui.py
│   ├── interpreter.py
│   ├── lexer.py
│   ├── main.py
│   ├── parser.py
│   ├── runner.py
│   ├── semantic.py
│   ├── text_utils.py
│   └── tokens.py
├── tests/
│   ├── __init__.py
│   └── test_*.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Requirements

- Python 3.10 or later.
- SQLite3 (included with Python).
- CustomTkinter (required only for the GUI).

Install the required package:

```bash
pip install -r requirements.txt
```

On Debian/Ubuntu Linux, install Tkinter if it is not already available:

```bash
sudo apt install python3-tk
```

The command-line interpreter uses Python's standard library.

## How to Run

Open a terminal in the SpendScript project directory.

### 1. Run the GUI

```bash
python -m src.gui
```

The GUI provides a code editor, output console, and financial summary. Users can run, open, and save SpendScript programs, as well as reset financial data.

### 2. Run a SpendScript Program

Run the sample program using the default database:

```bash
python -m src.main examples/sample.spend
```

Run the program using a custom database:

```bash
python -m src.main examples/sample.spend --db demo.db
```

The default database is `spendscript.db`, located in the project root directory.

## Language Syntax

### 1. Record an Expense

```text
spend 50000 for "Food" note "Lunch"
```

### 2. Record an Income

```text
earn 10000000 from "Salary"
```

### 3. Set a Budget

```text
budget 2000000 for "Food"
```

### 4. Check a Budget

```text
check budget "Food"
```

### 5. Display Financial Information

```text
show balance
show transactions
show total expenses
show total income
```

### 6. Arithmetic Expressions

SpendScript supports the following arithmetic operators:

- Addition: `+`
- Subtraction: `-`
- Multiplication: `*`
- Division: `/`
- Parentheses: `(` and `)`

Example:

```text
spend 25000 * 2 for "Food" note "Dinner"
```

## Language Rules

- Each statement must be written on a separate line.
- Comments begin with `#` and continue to the end of the line.
- Keywords are lowercase and case-sensitive.
- Category matching is case-insensitive.
- String values must be enclosed in double quotes.
- Monetary values must be positive integers and must not exceed `10^12`.
- Division must produce an exact integer result.
- Arithmetic expressions support standard operator precedence and parentheses.

For the complete language specification, see [`docs/language_spec.md`](docs/language_spec.md).

## Error Handling and Warnings

SpendScript detects three types of errors:

- **Lexical errors:** Invalid tokens or characters.
- **Syntax errors:** Statements that do not follow the language grammar.
- **Semantic errors:** Invalid values or operations, such as zero or negative transaction amounts and invalid division.

Errors include line numbers to help users identify problems.

Warnings are displayed when:

- An expense exceeds the budget of its category.
- The account balance becomes negative.

Warnings do not prevent valid transactions from being recorded.

## Database

SpendScript uses SQLite to persist financial transactions and budgets.

- Data is retained between program executions.
- The database is created automatically when needed.
- The GUI provides a **Reset Data** feature to clear transactions and budgets.
- The default database file is `spendscript.db`.

Database files are excluded from version control through `.gitignore`.

## Run Tests

From the project root directory, execute:

```bash
python -m unittest discover -s tests -t . -v
```

This command runs the project's automated unit tests.

## Authors

**Course:** Principles of Programming Languages (PPL)  
**University:** Ho Chi Minh City International University

**Team Members:**

1. Le Nguyen Hoai Nam
2. Tang Nghiep Tuan
3. Trinh Quoc Hoang