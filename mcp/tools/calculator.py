
import re

_ALLOWED = re.compile(r'^[0-9+\-*/(). %]+$')

def calc(expression: str):
    """
    Evaluate a simple arithmetic expression and return result as string.
    Only digits, whitespace and +-*/().% are allowed to reduce risk.
    """
    if not isinstance(expression, str):
        return "Error: expression must be a string."
    expr = expression.strip()
    if not expr:
        return "Error: empty expression."

    if not _ALLOWED.match(expr):
        return "Error: expression contains invalid characters."

    try:
        # eval used only after a strict character whitelist
        result = eval(expr, {"__builtins__": None}, {})
        return str(result)
    except Exception as e:
        return f"Error evaluating expression: {e}"
