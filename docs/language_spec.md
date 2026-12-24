# SpendScript – Language Specification

**Version:** 1.5  
**Project Type:** Domain-Specific Language (DSL)  
**Implementation Language:** Python 3.10 or later  
**Database:** SQLite  
**GUI Framework:** CustomTkinter

---

# 1. Introduction

SpendScript is a simple Domain-Specific Language (DSL) designed for personal income and expense management.

It allows users to record expenses, record income, set budgets, check budget usage, and display financial summaries through simple programming statements.

The main purpose of this project is to demonstrate fundamental concepts of Programming Language implementation, including lexical analysis, syntax analysis, abstract syntax trees, semantic analysis, and interpretation.

This document describes the language and the behavior of the reference implementation. Where the document gives an exact message or output format, the implementation produces exactly that text.

# 2. Language Features

SpendScript supports the following features:

1. Record expenses with categories and descriptions.
2. Record income with sources.
3. Set spending budgets for categories.
4. Check budget usage.
5. Display transaction history.
6. Calculate total expenses.
7. Calculate total income.
8. Calculate the current balance.
9. Support integer arithmetic expressions.
10. Store financial data persistently using SQLite.
11. Report lexical, syntax, and semantic errors with line numbers, and execute a program only when it is free of errors.
12. Report warnings when a budget is exceeded or the balance becomes negative.
13. Run programs from a graphical user interface (GUI) or from the command line.

# 3. Keywords

SpendScript uses the following reserved keywords:

| Keyword | Description |
|---|---|
| spend | Record an expense |
| earn | Record income |
| for | Specify an expense or budget category |
| from | Specify an income source |
| note | Specify an expense description |
| budget | Set a category budget |
| check | Check budget information |
| show | Display information |
| balance | Display current balance |
| transactions | Display transaction history |
| total | Calculate a total |
| expenses | Refer to total expenses |
| income | Refer to total income |

Keywords are lowercase and case-sensitive. For example, `spend` is valid, but `SPEND` and `Spend` are not recognized as keywords and produce a lexical error (see Section 8.5).

# 4. Data Types

SpendScript supports two basic data types.

## 4.1 NUMBER

A NUMBER is a non-negative integer literal.

Rules:

1. A NUMBER consists of ASCII digits (`0`–`9`) only.
2. Decimal points, thousands separators, and signs are not part of a NUMBER. There are no decimal literals.
3. Leading zeros are allowed and ignored (`007` has the value `7`).
4. A NUMBER immediately followed by letters, such as `50000abc`, is read as the NUMBER `50000` followed by the word `abc`, which is an unknown word (lexical error).
5. A literal that is too large to be represented (an extremely long sequence of digits) produces the lexical error `Number literal is too large.`
6. The range of monetary amounts is not checked by the Lexer. It is checked by the Semantic Analyzer on the final value of a statement's amount (see Sections 5.1 and 9).

Examples:

```text
10000
50000
1000000
```

The maximum allowed monetary amount is 1,000,000,000,000 (10^12).

## 4.2 STRING

A STRING is text enclosed in double quotation marks.

Examples:

```text
"Food"
"Lunch"
"Salary"
"Ăn uống"
```

Rules:

1. Strings must use double quotation marks.
2. A string may contain any character except a double quotation mark and a line break. There are no escape sequences.
3. Unicode characters are allowed inside strings (for example, Vietnamese text).
4. A string cannot span more than one line.
5. A string that is not closed before the end of the line produces the lexical error `Unterminated string.`
6. An empty string `""` is lexically valid. It is a semantic error when it is used as a required value (category, description, or income source).
7. The Lexer keeps the content of a string exactly as written, including capitalization and whitespace.
8. Leading and trailing whitespace is removed later, when the value is validated and stored (see Section 9.1). Internal whitespace is preserved.
9. The character `#` inside a string is ordinary text and does not start a comment.

# 5. Operators and Expressions

SpendScript supports integer arithmetic expressions wherever an amount is required.

| Operator | Operation | Precedence |
|---|---|---|
| `()` | Grouping | Highest |
| `*` | Multiplication | 2 |
| `/` | Division | 2 |
| `+` | Addition | 1 |
| `-` | Subtraction | 1 |

Operators with the same precedence are evaluated from left to right.

There is no unary minus. A NUMBER cannot carry a sign, and `-5` is a syntax error. Write `0 - 5` when a negative intermediate value is needed.

Examples:

```text
spend 10000 + 20000 for "Food" note "Lunch"

spend (50000 + 10000) * 2 for "Shopping" note "Items"

spend 25000 * 2 for "Food" note "Dinner"
```

## 5.1 Arithmetic Rules

1. All arithmetic uses integers. There are no decimal values.
2. Every division must be exact. The divisor must not be zero, and the division must leave no remainder. This applies to intermediate divisions as well: `(100 / 3) * 3` is an error.
3. Division by zero is a semantic error, including when the divisor is an expression, such as `100 / (5 - 5)`.
4. Intermediate results may be negative or larger than 10^12. They are not validated.
5. The final value of the amount in a `spend`, `earn`, or `budget` statement must be greater than zero and must not exceed 10^12.

Examples:

```text
spend 100 / 2 for "Food" note "Lunch"
```

Result: 50 (valid).

```text
spend 100 / 3 for "Food" note "Lunch"
```

Result: not an integer (semantic error: `Division result must be an integer.`).

```text
spend 10 - 20 for "Food" note "Lunch"
```

Result: -10 (semantic error: `Transaction amount must be greater than zero.`).

```text
spend 999999999999 * 2 for "Food" note "Lunch"
```

Result: 1,999,999,999,998 (semantic error: `Transaction amount must not exceed 1000000000000.`).

```text
spend 2000000000000 - 1999999999000 for "Food" note "Lunch"
```

Result: 1,000,000 (valid, because only the final value is checked).

# 6. Statement Syntax

SpendScript supports five statement types. Each statement is written on its own line.

## 6.1 Expense Statement

Syntax:

```text
spend amount for "category" note "description"
```

Example:

```text
spend 50000 for "Food" note "Lunch"
```

Description:

- `amount`: Expense amount (an expression).
- `category`: Expense category. The category identifies the type of expense and is used for budgets.
- `description`: Additional details about the transaction.

Both the category and the `note` description are required.

Effects: the expense is stored, a confirmation line is displayed, and the budget and balance warnings of Section 10 are evaluated.

## 6.2 Income Statement

Syntax:

```text
earn amount from "source"
```

Example:

```text
earn 10000000 from "Salary"
```

Description:

- `amount`: Income amount (an expression).
- `source`: Income source.

Effects: the income is stored and a confirmation line is displayed. Income never produces warnings.

## 6.3 Budget Statement

Syntax:

```text
budget amount for "category"
```

Example:

```text
budget 3000000 for "Food"
```

Description:

- `amount`: Budget amount (an expression).
- `category`: Category associated with the budget.

Setting a budget for an existing category replaces its previous amount. The display name of the category is the spelling used by the first budget statement for that category.

A budget statement does not produce warnings, even when the new budget is lower than the amount already spent. Use `check budget` to see the status.

## 6.4 Check Budget Statement

Syntax:

```text
check budget "category"
```

Example:

```text
check budget "Food"
```

When a budget exists for the category, the interpreter displays:

- the budget amount,
- the total expenses for the category,
- the remaining budget (never negative; `0` when the budget is exceeded),
- the exceeded amount, only when the budget is exceeded.

When no budget exists for the category, the interpreter displays `No budget set for '<category>'.` This is an ordinary message. It is not an error or a warning.

## 6.5 Show Statements

SpendScript supports the following display commands:

```text
show balance
show transactions
show total expenses
show total income
```

Descriptions:

| Statement | Output |
|---|---|
| show balance | Current balance |
| show transactions | Transaction history (all stored transactions, in order of recording) |
| show total expenses | Total expenses |
| show total income | Total income |

# 7. Grammar (EBNF)

The grammar uses Extended Backus-Naur Form (EBNF).

Notation:

- `=` defines a grammar rule.
- `|` represents alternatives.
- `{ }` means zero or more repetitions.
- `[ ]` means an optional element.
- `( )` groups grammar elements.
- Terminal symbols are represented using uppercase token names.

## 7.1 Program Grammar

```text
program = { line }, EOF ;

line    = [ statement ], NEWLINE ;
```

## 7.2 Statement Grammar

```text
statement       = spend_stmt
                | earn_stmt
                | budget_stmt
                | check_stmt
                | show_stmt ;

spend_stmt      = SPEND, expression, FOR, STRING,
                  NOTE, STRING ;

earn_stmt       = EARN, expression, FROM, STRING ;

budget_stmt     = BUDGET, expression, FOR, STRING ;

check_stmt      = CHECK, BUDGET, STRING ;

show_stmt       = SHOW, show_type ;

show_type       = BALANCE
                | TRANSACTIONS
                | TOTAL, ( EXPENSES | INCOME ) ;
```

## 7.3 Expression Grammar

```text
expression      = term, { (PLUS | MINUS), term } ;

term            = factor, { (STAR | SLASH), factor } ;

factor          = NUMBER
                | LPAREN, expression, RPAREN ;
```

Notes:

- Each statement is written on a separate line. Empty lines and comment-only lines are allowed.
- The program ends with EOF.
- The grammar is suitable for a recursive descent parser with one-token lookahead. Every statement starts with a distinct keyword. In `show_type`, the parser consumes `TOTAL` and then selects `EXPENSES` or `INCOME`.
- Parentheses only group sub-expressions. They do not create nodes in the AST.

# 8. Lexical Rules

The Lexer converts source code into a sequence of tokens. Every token records its line and column. Both start at 1.

## 8.1 Token Types

| Token Type | Example |
|---|---|
| SPEND | spend |
| EARN | earn |
| FOR | for |
| FROM | from |
| NOTE | note |
| BUDGET | budget |
| CHECK | check |
| SHOW | show |
| BALANCE | balance |
| TRANSACTIONS | transactions |
| TOTAL | total |
| EXPENSES | expenses |
| INCOME | income |
| NUMBER | 50000 |
| STRING | "Lunch" |
| PLUS | + |
| MINUS | - |
| STAR | * |
| SLASH | / |
| LPAREN | ( |
| RPAREN | ) |
| NEWLINE | Line terminator |
| EOF | End of input |

## 8.2 Whitespace and Newlines

1. Spaces and tabs between tokens are ignored.
2. Every line ends with a NEWLINE token. Both LF (`\n`) and CRLF (`\r\n`) are recognized, and a CRLF sequence is one NEWLINE token.
3. Blank lines and comment-only lines are allowed. They produce NEWLINE tokens that the Parser skips.
4. A carriage return that is not followed by a line feed is a lexical error: `Invalid character '\r'.`
5. Whitespace inside strings is preserved.

## 8.3 Comment Rules

Comments start with `#` outside strings and continue until the end of the current line.

Example:

```text
# Record monthly expenses
spend 50000 for "Food" note "Lunch"
```

Comments are ignored by the Lexer. The newline that ends the comment line is still recognized.

The `#` character inside a string is part of the string:

```text
spend 50000 for "Food" note "Lunch #1"
```

In this example, `Lunch #1` is the complete description.

## 8.4 String Rules

See Section 4.2. In summary:

1. Strings start and end with double quotation marks on the same line.
2. An unterminated string produces the lexical error `Unterminated string.` The error ends at the end of the line, and the Lexer continues with the next line.

## 8.5 Words

A word starts with an ASCII letter or an underscore and continues with ASCII letters, digits, or underscores.

A word is compared exactly (case-sensitively) with the keyword table of Section 3. A word that is not a keyword produces the lexical error:

```text
Unknown word '<word>'.
```

Example:

```text
SPEND 50000 for "Food" note "Lunch"
```

Result:

```text
Lexical Error (line 1, column 1): Unknown word 'SPEND'.
```

## 8.6 Invalid Characters

Any character outside strings and comments that is not part of a token (for example `@`, `$`, `,`, `.`, or a non-ASCII letter) produces the lexical error:

```text
Invalid character '<character>'.
```

Example:

```text
spend @50000 for "Food" note "Lunch"
```

Result:

```text
Lexical Error (line 1, column 7): Invalid character '@'.
```

After a lexical error, the Lexer continues scanning so that all lexical errors of the program are reported.

## 8.7 End of Input

The Lexer always generates an EOF token at the end of the source code.

If the source code is not empty and does not end with a newline character, the Lexer generates a NEWLINE token before EOF, so the final line can be parsed with the program grammar. An empty source produces only the EOF token.

# 9. Semantic Rules

Semantic Analysis checks whether syntactically valid statements follow the business rules of the language. The language has no variables, so the value of every amount expression can be computed during analysis. The Semantic Analyzer does not read the database.

For each statement, the following rules apply:

1. The amount of `spend`, `earn`, and `budget` is evaluated. Division errors are reported (Section 5.1).
2. The final amount must be greater than zero.
3. The final amount must not exceed 10^12.
4. Categories, descriptions, and income sources must not be empty after trimming whitespace. The category of `check budget` is checked in the same way.

Behavior of the analysis:

- All statements are analyzed, and all errors are collected.
- The independent checks of one statement are all reported, in this order: the amount first, then the strings. For example, `spend 0 for "" note "  "` produces three errors.
- When an amount expression cannot be evaluated (division error), only that error is reported for the amount.

Related rules of the language:

5. Transactions are allowed even when no budget has been defined for the category.
6. Setting a budget for an existing category replaces the previous budget.
7. Category matching is case-insensitive (Section 9.2), and the original capitalization is preserved for display.

## 9.1 String Trimming

Required string values (categories, descriptions, and income sources) are trimmed of leading and trailing whitespace before validation and before storage. Whitespace between words is preserved. The AST keeps the original literal, and the trimmed value is used for validation, storage, and display.

Examples:

```text
"  Food  "          -> "Food"
"  Lunch break  "   -> "Lunch break"
"  Part-time Job  " -> "Part-time Job"
```

A string that contains only whitespace is considered empty and produces a semantic error.

## 9.2 Category Normalization

Categories are compared using a normalized key. The key is computed as follows:

1. Remove leading and trailing whitespace.
2. Apply Unicode NFC normalization.
3. Apply case folding.

Conceptually:

```python
category_key = unicodedata.normalize(
    "NFC", category.strip()
).casefold()
```

The key is used for budget lookup and for adding up the expenses of a category. For example, `Food`, `food`, and `FOOD` are the same category. The Vietnamese text `Ăn uống` is the same category whether `Ă` is typed as one character or as `A` followed by a combining mark.

The category name that is displayed is the trimmed original text. Each expense keeps its own spelling. A budget keeps the spelling of its first statement.

## 9.3 Semantic Error Messages

| Situation | Message |
|---|---|
| `spend` or `earn` amount is zero or negative | `Transaction amount must be greater than zero.` |
| `budget` amount is zero or negative | `Budget amount must be greater than zero.` |
| `spend` or `earn` amount exceeds 10^12 | `Transaction amount must not exceed 1000000000000.` |
| `budget` amount exceeds 10^12 | `Budget amount must not exceed 1000000000000.` |
| Empty category | `Category cannot be empty.` |
| Empty description | `Description cannot be empty.` |
| Empty income source | `Income source cannot be empty.` |
| Division by zero | `Division by zero is not allowed.` |
| Division with a remainder | `Division result must be an integer.` |

# 10. Budget and Balance Rules

Budget and balance rules are applied by the Interpreter while the program runs, because they depend on the data stored in the database. Only `spend` statements produce warnings.

## 10.1 Budget Exceeded

After a `spend` statement is executed, the Interpreter checks the budget of the expense's category. If the total spending of the category is greater than its budget, a warning is generated.

Example (the income is included so that no balance warning appears):

```text
earn 10000000 from "Salary"
budget 100000 for "Food"
spend 80000 for "Food" note "Lunch"
spend 50000 for "Food" note "Dinner"
```

Output:

```text
Income recorded: 10000000 from Salary.
Budget set: 100000 for Food.
Expense recorded: 80000 for Food (Lunch).
Expense recorded: 50000 for Food (Dinner).
Warning (line 4): Budget exceeded for Food.
Budget: 100000
Total spent: 130000
Exceeded: 30000
```

The transaction is still recorded. The category name in the warning is the display name of the budget. Budget usage is calculated from all stored expenses of the category. Monthly budget periods are not implemented.

## 10.2 Repeated Budget Warnings

A budget warning is generated after every `spend` statement for which the category's total expenses remain greater than its budget. If the budget is already exceeded, another expense in the same category generates another warning.

## 10.3 Insufficient Balance

Expenses are allowed even when they exceed the current balance. After a `spend` statement is executed, if the balance is negative, a warning is generated and the transaction is still recorded.

Example:

```text
earn 100000 from "Salary"
spend 200000 for "Food" note "Shopping"
```

Output:

```text
Income recorded: 100000 from Salary.
Expense recorded: 200000 for Food (Shopping).
Warning (line 2): Insufficient balance.
Current balance: -100000
```

## 10.4 Repeated Insufficient Balance Warnings

A balance warning is generated after every `spend` statement for which the balance is negative. If the balance is already negative, another expense generates another warning.

## 10.5 Order of Warnings

When one `spend` statement causes both warnings, the budget warning is displayed first and the balance warning second. Both appear immediately after the confirmation line of the statement.

## 10.6 Balance Calculation

The current balance is calculated using:

```text
Balance = Total Income - Total Expenses
```

The balance includes all stored income and expense transactions, including those recorded by earlier runs.

# 11. Case Sensitivity

Different elements follow different case-sensitivity rules.

| Element | Rule |
|---|---|
| Keywords | Case-sensitive (lowercase only) |
| Categories | Case-insensitive, with Unicode normalization (Section 9.2) |
| Descriptions | Case-sensitive |
| Income sources | Case-sensitive |

Example:

```text
budget 1000000 for "Food"

spend 50000 for "food" note "Lunch"
```

`Food` and `food` are treated as the same category. The expense is counted toward the `Food` budget, and the original spelling of each value is preserved for display.

# 12. Error Handling

SpendScript distinguishes between errors, warnings, and runtime errors.

## 12.1 Message Format

| Kind | Format |
|---|---|
| Lexical error | `Lexical Error (line L, column C): message` |
| Syntax error | `Syntax Error (line L, column C): message` |
| Semantic error | `Semantic Error (line L): message` |
| Warning | `Warning (line L): message` |
| Runtime error | `Runtime Error: message` |

Line and column numbers start at 1. A syntax error points to the token at which the problem was detected. Semantic errors and warnings refer to the line of the statement, except for division errors, which refer to the line of the division operator.

Warning messages may span several lines (Section 10).

## 12.2 Lexical Errors

Lexical errors occur when the Lexer finds an invalid character, an unknown word, an unterminated string, or an oversized number.

| Situation | Message |
|---|---|
| Unknown word | `Unknown word '<word>'.` |
| Invalid character | `Invalid character '<character>'.` |
| Carriage return without line feed | `Invalid character '\r'.` |
| String not closed on its line | `Unterminated string.` |
| Number literal too large | `Number literal is too large.` |

## 12.3 Syntax Errors

Syntax errors occur when a statement does not follow the grammar.

| Situation | Message |
|---|---|
| A line does not start with a statement keyword | `Expected a statement.` |
| `for` is missing in `spend` or `budget` | `Expected keyword 'for'.` |
| String missing after `for` | `Expected a string after 'for'.` |
| `note` is missing in `spend` | `Expected keyword 'note'.` |
| String missing after `note` | `Expected a string after 'note'.` |
| `from` is missing in `earn` | `Expected keyword 'from'.` |
| String missing after `from` | `Expected a string after 'from'.` |
| `check` is not followed by `budget` | `Expected keyword 'budget' after 'check'.` |
| String missing after `check budget` | `Expected a string after 'check budget'.` |
| `show` is not followed by a valid form | `Expected 'balance', 'transactions' or 'total' after 'show'.` |
| `total` is not followed by `expenses` or `income` | `Expected keyword 'expenses' or 'income' after 'total'.` |
| An operand is missing in an expression | `Expected a number or '('.` |
| A closing parenthesis is missing | `Expected ')' after expression.` |
| Extra tokens after a complete statement | `Unexpected token '<token>' after statement.` |

Examples:

```text
spend 50000 "Food" note "Lunch"
```

```text
Syntax Error (line 1, column 13): Expected keyword 'for'.
```

```text
show balance 5
```

```text
Syntax Error (line 1, column 14): Unexpected token '5' after statement.
```

## 12.4 Semantic Errors

Semantic errors occur when a statement is syntactically correct but violates the rules of Section 9. The messages are listed in Section 9.3.

Example:

```text
spend 0 for "Food" note "Lunch"
```

```text
Semantic Error (line 1): Transaction amount must be greater than zero.
```

## 12.5 Warnings

Warnings indicate potential financial problems. They do not stop execution and do not prevent a valid transaction from being recorded.

- Budget exceeded (Section 10.1).
- Insufficient balance (Section 10.3).

## 12.6 Runtime Errors

A runtime error is an unexpected failure while a validated program runs, such as a database failure or an expression nested too deeply for the interpreter.

| Situation | Message |
|---|---|
| Expression nested too deeply | `Runtime Error: The expression is too deeply nested.` |
| Any other unexpected failure | `Runtime Error: <description of the failure>` |

When a runtime error occurs, every change made by the current run is rolled back (Section 13.5) and the results of that run are discarded.

## 12.7 Error Collection and Execution Policy

SpendScript uses a validation-before-execution approach. Each validation stage reports all the errors it can detect within that stage.

1. The Lexer processes the entire source code and collects lexical errors.
2. If lexical errors exist, the pipeline stops. The Parser is not run.
3. The Parser checks the entire token sequence and builds the Abstract Syntax Tree (AST). After an error in a statement, the Parser skips to the end of the line and continues, so that errors in later statements are also reported.
4. If syntax errors exist, the pipeline stops.
5. The Semantic Analyzer checks all statements.
6. If semantic errors exist, the pipeline stops.
7. Only when all validation stages succeed does the Interpreter execute the program.
8. Warnings do not prevent execution.

No transaction or budget changes are saved when lexical, syntax, or semantic errors are detected. The error recovery of the Parser is only for error reporting; it never allows an invalid program to run.

# 13. Database Rules

SpendScript uses SQLite for persistent data storage. The database stores transaction records and budget records. The default database file is `spendscript.db` in the project root directory. A different file can be selected from the command line.

## 13.1 Data Persistence

1. Transaction records remain stored between program executions.
2. Running the same program again creates additional transaction records.
3. Existing records are not deleted when the application starts.
4. Budget records remain stored between program executions.
5. Setting a budget for an existing category updates its amount instead of creating a duplicate budget.
6. The application provides a way to reset stored data (the **Reset Data** command of the GUI). A reset deletes all transactions and budgets, and transaction identifiers restart at 1.

## 13.2 Transaction Records

Table `transactions`:

| Field | Description |
|---|---|
| id | Unique transaction identifier (automatically increasing) |
| type | `income` or `expense` |
| amount | Positive integer amount, at most 10^12 |
| category | Original category name (trimmed); NULL for income |
| category_key | Normalized category key; NULL for income |
| description | Expense description; NULL for income |
| source | Income source; NULL for expense |
| created_at | Local date and time when the transaction was recorded (`YYYY-MM-DD HH:MM:SS`) |

An expense has `category`, `category_key`, and `description` and no `source`. An income has `source` and no `category`, `category_key`, or `description`. The database enforces this with a `CHECK` constraint.

The `category_key` field is used to retrieve expenses regardless of category capitalization or Unicode representation.

## 13.3 Budget Records

Table `budgets`:

| Field | Description |
|---|---|
| category_key | Normalized category key (primary key) |
| category | Display name of the category (spelling of the first budget statement) |
| amount | Positive integer budget amount, at most 10^12 |
| updated_at | Local date and time of the last change |

Each category can have only one budget. Assigning a new budget to an existing category replaces its amount.

## 13.4 Database Operations

The database layer supports the following operations:

1. Insert a new income transaction.
2. Insert a new expense transaction.
3. Insert or update a category budget.
4. Retrieve the transaction history, ordered by identifier.
5. Calculate total income.
6. Calculate total expenses.
7. Calculate the current balance.
8. Retrieve budget information for a category.
9. Retrieve the total expenses of a category by `category_key`.
10. Compute the status of a budget (budget, total spent, remaining, exceeded).
11. Reset all stored data.

Example query for calculating the expenses of a category:

```sql
SELECT COALESCE(SUM(amount), 0)
FROM transactions
WHERE type = 'expense'
AND category_key = ?;
```

The application uses parameterized SQL queries to prevent SQL injection. The database also validates every value it stores (positive integer amounts up to 10^12, non-empty text) as a second line of defense behind the Semantic Analyzer.

## 13.5 Database Transaction Management

The Interpreter uses SQLite transactions to keep the data consistent.

1. A program that passes all validation stages is executed inside one database transaction.
2. The changes are committed when the execution completes successfully.
3. If any failure occurs during execution, all changes made by that execution are rolled back, and the existing records remain unchanged.
4. Transactions can be nested. Only the outermost one starts, commits, or rolls back the database transaction.

This prevents partially completed executions from leaving inconsistent financial data.

# 14. Program Output

The Interpreter produces a sequence of results. Warnings appear in the sequence immediately after the statement that caused them. The Formatter converts each result to text as follows. Amounts are printed as plain integers.

| Result | Text |
|---|---|
| Expense recorded | `Expense recorded: <amount> for <category> (<description>).` |
| Income recorded | `Income recorded: <amount> from <source>.` |
| Budget set | `Budget set: <amount> for <category>.` |
| Budget status | See below |
| No budget | `No budget set for '<category>'.` |
| Balance | `Current balance: <value>` |
| Total expenses | `Total expenses: <value>` |
| Total income | `Total income: <value>` |
| Transaction history | See below |
| No transactions | `No transactions found.` |
| Warning | `Warning (line L): <message>` |

Budget status (the `Exceeded` line appears only when the budget is exceeded):

```text
Budget for <category>:
Budget: <budget>
Total spent: <total spent>
Remaining: <remaining>
Exceeded: <exceeded amount>
```

Transaction history (one line per transaction, listing all stored transactions in order of identifier; the time is the local time of recording):

```text
Transaction History:
#1 | 2026-12-22 09:00:00 | income  | 10000000 | Salary
#2 | 2026-12-22 09:00:00 | expense | 50000    | Food | Lunch
```

The line of an income shows its source. The line of an expense shows its category and description. The type is padded to 7 characters and the amount to 8 characters so that the columns align.

# 15. Abstract Syntax Tree

The Parser builds the following tree. Every node records the line of its first token or operator.

| Node | Fields |
|---|---|
| Program | statements (a tuple of statements) |
| SpendStmt | amount (expression), category, description |
| EarnStmt | amount (expression), source |
| BudgetStmt | amount (expression), category |
| CheckBudgetStmt | category |
| ShowStmt | show type: `balance`, `transactions`, `total expenses`, or `total income` |
| NumberExpr | value |
| BinaryExpr | left, operator (`ADD`, `SUBTRACT`, `MULTIPLY`, `DIVIDE`), right |

The strings of the statements keep the original literal text. The tree contains no node for parentheses.

# 16. Execution Pipeline and Architecture

The pipeline of SpendScript is:

```text
Source Code -> Lexer -> Tokens -> Parser -> AST -> Semantic Analyzer
            -> Interpreter (with Database) -> Formatter -> GUI / Command line
```

The execution process consists of the following stages:

1. **Source Code:** The user writes SpendScript statements in the GUI editor or in a `.spend` file (UTF-8).
2. **Lexical Analysis:** The Lexer converts source code into tokens and collects lexical errors.
3. **Syntax Analysis:** If lexical analysis succeeds, the Parser checks the tokens against the grammar and builds the AST. It collects syntax errors.
4. **Semantic Analysis:** If parsing succeeds, the Semantic Analyzer evaluates the amounts and checks the semantic rules.
5. **Validation:** If any error exists, execution stops and the errors are reported.
6. **Interpretation:** The Interpreter executes the validated AST inside one database transaction.
7. **Database Operations:** SQLite stores and retrieves the financial data.
8. **Output:** The Formatter converts the results, warnings, and errors to text, and the GUI or the command line displays them.

The runner executes this pipeline. It also converts unexpected failures into runtime errors (Section 12.6).

Modules:

| Module | Responsibility |
|---|---|
| `tokens.py` | Token types, keyword table, `Token` |
| `lexer.py` | Lexical analysis |
| `ast_nodes.py` | AST node definitions |
| `parser.py` | Syntax analysis |
| `text_utils.py` | String trimming and category normalization |
| `expression_evaluator.py` | Integer evaluation of expressions |
| `semantic.py` | Semantic analysis |
| `database.py` | SQLite storage and transactions |
| `interpreter.py` | Execution of the AST |
| `formatter.py` | Text output of results and diagnostics |
| `runner.py` | Complete pipeline and runtime error handling |
| `errors.py` | Error and warning objects |
| `constants.py` | Shared constants (maximum amount, default database path) |
| `main.py` | Command-line interface |
| `gui.py` | Graphical user interface |

# 17. User Interfaces

## 17.1 Command Line

```text
python -m src.main <file.spend> [--db <database file>]
```

- Results and warnings are printed to standard output, in order. Errors are printed to standard error.
- After a successful run, `Execution completed successfully.` is printed.
- The exit code is 0 for success and 1 for any failure (language errors, an unreadable file, or a database that cannot be opened).

## 17.2 Graphical User Interface

```text
python -m src.gui
```

The GUI contains:

- a code editor and a toolbar with **Run** (also the **F5** key), **Open**, **Save**, **Clear Editor**, and **Reset Data** (with a confirmation dialog),
- an output console where normal results are green, warnings are yellow, and errors are red, followed by `Execution completed successfully.` or `Execution failed.`,
- a Financial Summary with the balance, total income, total expenses, and the number of transactions, refreshed after every run and reset,
- a status bar.

An empty editor produces the message `No source code to execute.` Files are read and written as UTF-8 with the extension `.spend`.

# 18. Project Scope

## 18.1 Included Features

Version 1.5 includes:

- Expense recording.
- Income recording.
- Category budgets.
- Budget checking.
- Transaction history.
- Total income calculation.
- Total expenses calculation.
- Balance calculation.
- Integer arithmetic expressions.
- SQLite data persistence with transactional execution.
- Graphical user interface and command-line interface.
- Lexical, syntax, and semantic error handling with line numbers.
- Budget and balance warnings.
- Unicode-aware category matching.

## 18.2 Excluded Features

To keep the project manageable, the following features are not included in version 1.5:

- Conditional statements (`if/else`).
- Loops (`for`, `while`).
- User-defined functions.
- Variables.
- Arrays and advanced data structures in the language.
- Decimal number literals and unary minus.
- Monthly budget periods.
- Comparing categories or periods (the `compare` command considered in the early design).
- Editing or deleting individual transactions.
- Data visualization and advanced financial reports.
- External banking integration.

# 19. Sample Program

The following program (`examples/sample.spend`) demonstrates the main features of SpendScript.

```text
# Record income
earn 10000000 from "Salary"

# Set food budget
budget 3000000 for "Food"

# Record expenses
spend 50000 for "Food" note "Lunch"
spend 30000 for "Food" note "Coffee"

spend 200000 for "Entertainment" note "Movie"

# Arithmetic expression
spend 25000 * 2 for "Food" note "Dinner"

# Check budget
check budget "Food"

# Display financial summaries
show balance
show transactions
show total expenses
show total income
```

Output for a fresh database (the times depend on the moment of execution):

```text
Income recorded: 10000000 from Salary.
Budget set: 3000000 for Food.
Expense recorded: 50000 for Food (Lunch).
Expense recorded: 30000 for Food (Coffee).
Expense recorded: 200000 for Entertainment (Movie).
Expense recorded: 50000 for Food (Dinner).
Budget for Food:
Budget: 3000000
Total spent: 130000
Remaining: 2870000
Current balance: 9670000
Transaction History:
#1 | 2026-12-22 09:00:00 | income  | 10000000 | Salary
#2 | 2026-12-22 09:00:00 | expense | 50000    | Food | Lunch
#3 | 2026-12-22 09:00:00 | expense | 30000    | Food | Coffee
#4 | 2026-12-22 09:00:00 | expense | 200000   | Entertainment | Movie
#5 | 2026-12-22 09:00:00 | expense | 50000    | Food | Dinner
Total expenses: 330000
Total income: 10000000
```

Expected results:

| Information | Expected Result |
|---|---:|
| Total income | 10,000,000 |
| Total expenses | 330,000 |
| Current balance | 9,670,000 |
| Food budget | 3,000,000 |
| Food expenses | 130,000 |
| Remaining food budget | 2,870,000 |

The sample program produces no warnings. Running it a second time on the same database records the transactions again, so the totals double (Section 13.1).

# 20. Testing

Each component has automated unit tests written with Python's `unittest` module: the Lexer, Parser, expression evaluator, Semantic Analyzer, text utilities, database, Interpreter, Formatter, and the command-line interface. The tests build their inputs from source code or hand-made AST nodes and use an in-memory or temporary database. They run with:

```text
python -m unittest discover -s tests -t . -v
```

---

**Revision note (version 1.5).** This version aligns the specification with the implementation: the exact error and warning messages and their format, the output format of every statement, the database schema (`source` column for income, `category` and `category_key` columns, local timestamps, identifier reset), the rule that only the final amount is range-checked, the lexical details (words, numbers, carriage returns, positions), the AST, the architecture, and the two user interfaces. Duplicated rules of earlier versions were merged.

**End of SpendScript Language Specification – Version 1.5**