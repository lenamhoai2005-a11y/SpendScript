
from src.errors import Diagnostic


# ==========================================
# Diagnostic Formatting
# ==========================================

def format_diagnostic(item):
    """
    Format an error or warning Diagnostic.
    """

    if not isinstance(item, Diagnostic):
        raise TypeError(
            "format_diagnostic() expects a Diagnostic."
        )

    return str(item)


# ==========================================
# Transaction Formatting
# ==========================================

def _format_transaction(transaction):
    """
    Format one transaction as a single line.
    """

    transaction_id = transaction["id"]
    created_at = transaction["created_at"]
    transaction_type = transaction["type"]
    amount = str(transaction["amount"])

    if transaction_type == "income":
        detail = transaction["source"]

    elif transaction_type == "expense":
        detail = (
            f"{transaction['category']} | "
            f"{transaction['description']}"
        )

    else:
        raise ValueError(
            f"Unsupported transaction type: {transaction_type}"
        )

    return (
        f"#{transaction_id} | "
        f"{created_at} | "
        f"{transaction_type.ljust(7)} | "
        f"{amount.ljust(8)} | "
        f"{detail}"
    )


# ==========================================
# Output Formatting
# ==========================================

def format_output(item):
    """
    Format one Interpreter output item into readable text.
    """

    if not isinstance(item, dict):
        raise TypeError(
            "format_output() expects a dictionary."
        )

    output_type = item.get("type")

    # --------------------------------------
    # Expense
    # --------------------------------------

    if output_type == "expense":

        return (
            f"Expense recorded: "
            f"{item['amount']} for "
            f"{item['category']} "
            f"({item['description']})."
        )

    # --------------------------------------
    # Income
    # --------------------------------------

    elif output_type == "income":

        return (
            f"Income recorded: "
            f"{item['amount']} from "
            f"{item['source']}."
        )

    # --------------------------------------
    # Budget
    # --------------------------------------

    elif output_type == "budget":

        return (
            f"Budget set: "
            f"{item['amount']} for "
            f"{item['category']}."
        )

    # --------------------------------------
    # Budget Status
    # --------------------------------------

    elif output_type == "budget_status":

        if "message" in item:
            return item["message"]

        lines = [
            f"Budget for {item['category']}:",
            f"Budget: {item['budget']}",
            f"Total spent: {item['total_spent']}",
            f"Remaining: {max(0, item['remaining'])}",
        ]

        if item["exceeded"] > 0:
            lines.append(
                f"Exceeded: {item['exceeded']}"
            )

        return "\n".join(lines)

    # --------------------------------------
    # Balance
    # --------------------------------------

    elif output_type == "balance":

        return (
            f"Current balance: {item['value']}"
        )

    # --------------------------------------
    # Transactions
    # --------------------------------------

    elif output_type == "transactions":

        transactions = item["value"]

        if not transactions:
            return "No transactions found."

        formatted_transactions = [
            _format_transaction(transaction)
            for transaction in transactions
        ]

        return (
            "Transaction History:\n"
            + "\n".join(formatted_transactions)
        )

    # --------------------------------------
    # Total Expenses
    # --------------------------------------

    elif output_type == "total_expenses":

        return (
            f"Total expenses: {item['value']}"
        )

    # --------------------------------------
    # Total Income
    # --------------------------------------

    elif output_type == "total_income":

        return (
            f"Total income: {item['value']}"
        )

    # --------------------------------------
    # Warning
    # --------------------------------------

    elif output_type == "warning":

        return format_diagnostic(
            item["diagnostic"]
        )

    # --------------------------------------
    # Unsupported Output
    # --------------------------------------

    raise ValueError(
        f"Unsupported output type: {output_type}"
    )
