
from src.ast_nodes import NumberExpr, BinaryExpr, BinaryOp


class EvaluationError(Exception):
    """Raised when an arithmetic expression cannot be evaluated."""

    def __init__(self, message, line=None):
        super().__init__(message)
        self.message = message
        self.line = line


def evaluate(expr) -> int:
    """
    Evaluate an arithmetic expression represented by an AST.
    """

    if isinstance(expr, NumberExpr):
        return expr.value

    elif isinstance(expr, BinaryExpr):
        left = evaluate(expr.left)
        right = evaluate(expr.right)

        if expr.operator == BinaryOp.ADD:
            return left + right

        elif expr.operator == BinaryOp.SUBTRACT:
            return left - right

        elif expr.operator == BinaryOp.MULTIPLY:
            return left * right

        elif expr.operator == BinaryOp.DIVIDE:
            if right == 0:
                raise EvaluationError(
                    "Division by zero is not allowed.",
                    expr.line
                )

            if left % right != 0:
                raise EvaluationError(
                    "Division result must be an integer.",
                    expr.line
                )

            return left // right

        else:
            raise EvaluationError(
                "Unsupported binary operator.",
                expr.line
            )

    raise EvaluationError(
        "Unsupported expression type.",
        getattr(expr, "line", None)
    )
