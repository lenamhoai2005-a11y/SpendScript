
from dataclasses import dataclass

from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer
from src.interpreter import Interpreter
from src.formatter import format_output, format_diagnostic


@dataclass(frozen=True)
class RunResult:
    """
    Result returned by run_source().

    Attributes:
        success: Whether the program executed successfully.
        items: Tuple of (kind, text) pairs.

    Kinds:
        output
        warning
        error
    """

    success: bool
    items: tuple


def _run_pipeline(source, database):
    """
    Execute source code through the complete SpendScript pipeline.

    Pipeline:
        Source
        -> Lexer
        -> Parser
        -> Semantic Analyzer
        -> Interpreter
        -> Formatter

    This function handles language errors.
    Runtime exceptions are handled by run_source().
    """

    items = []

    # ==========================================
    # 1. Lexical Analysis
    # ==========================================

    lexer = Lexer(source)
    tokens, lexical_errors = lexer.scan_tokens()

    if lexical_errors:
        items.extend(
            ("error", format_diagnostic(error))
            for error in lexical_errors
        )

        return RunResult(False, tuple(items))

    # ==========================================
    # 2. Syntax Analysis
    # ==========================================

    parser = Parser(tokens)
    program, syntax_errors = parser.parse()

    if syntax_errors:
        items.extend(
            ("error", format_diagnostic(error))
            for error in syntax_errors
        )

        return RunResult(False, tuple(items))

    # ==========================================
    # 3. Semantic Analysis
    # ==========================================

    analyzer = SemanticAnalyzer()
    semantic_errors = analyzer.analyze(program)

    if semantic_errors:
        items.extend(
            ("error", format_diagnostic(error))
            for error in semantic_errors
        )

        return RunResult(False, tuple(items))

    # ==========================================
    # 4. Interpretation
    # ==========================================

    interpreter = Interpreter(database)
    outputs, _ = interpreter.execute(program)

    # ==========================================
    # 5. Formatting
    # ==========================================

    for output in outputs:

        if output["type"] == "warning":
            text = format_diagnostic(
                output["diagnostic"]
            )

            items.append(("warning", text))

        else:
            text = format_output(output)

            items.append(("output", text))

    return RunResult(True, tuple(items))


def run_source(source, database):
    """
    Public entry point for executing SpendScript source code.

    Returns:
        RunResult
    """

    try:
        return _run_pipeline(source, database)

    except RecursionError:
        return RunResult(
            False,
            (
                (
                    "error",
                    "Runtime Error: The expression is too deeply nested."
                ),
            )
        )

    except Exception as error:
        return RunResult(
            False,
            (
                (
                    "error",
                    f"Runtime Error: {error}"
                ),
            )
        )
