"""A bounded expression grammar. Offsets refer to the original input."""

from __future__ import annotations

import re
from decimal import Decimal

from calc_cli.core import CalculationError, calculate, decimal_value

MAX_LENGTH = 1024
MAX_TOKENS = 256
MAX_DEPTH = 64
_TOKEN = re.compile(
    r"(?P<number>(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)"
    r"|ans\b|\*\*|[()+*/%^-]|(?P<invalid>\S)",
    re.IGNORECASE | re.ASCII,
)
_PRIORITY = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "^": 4, "**": 4}
_UNARY = 3


class ExpressionError(ValueError):
    def __init__(self, message: str, offset: int, status: int = 2):
        super().__init__(message)
        self.offset = offset
        self.status = status


def evaluate(source: str, ans: Decimal | None = None) -> Decimal:
    if len(source) > MAX_LENGTH:
        raise ExpressionError(
            f"Limit expressions to {MAX_LENGTH} characters.", MAX_LENGTH
        )
    tokens = []
    for match in _TOKEN.finditer(source):
        if match.lastgroup == "invalid":
            raise ExpressionError("Unsupported character.", match.start())
        tokens.append(
            (match.group().lower(), match.start(), match.lastgroup == "number")
        )
    if len(tokens) > MAX_TOKENS:
        raise ExpressionError(
            f"Limit expressions to {MAX_TOKENS} tokens.", tokens[MAX_TOKENS][1]
        )
    tokens.append(("", len(source), False))
    index = 0

    def parse(minimum: int, depth: int) -> Decimal:
        nonlocal index
        token, start, is_number = tokens[index]
        if depth > MAX_DEPTH:
            raise ExpressionError("Expression is nested too deeply.", start)
        index += 1
        if token == "(":
            value = parse(1, depth + 1)
            if tokens[index][0] != ")":
                raise ExpressionError("Expected ')'.", tokens[index][1])
            index += 1
        elif token in ("+", "-"):
            operand = parse(_UNARY, depth + 1)
            value = operand.copy_negate() if token == "-" else operand
        elif token == "ans":
            if ans is None:
                raise ExpressionError("No previous result for 'ans'.", start, 1)
            value = ans
        elif is_number:
            try:
                value = decimal_value(token)
            except CalculationError as exc:
                raise ExpressionError(str(exc), start, 1) from exc
        else:
            raise ExpressionError("Expected a number, 'ans' or '('.", start)

        while (priority := _PRIORITY.get(tokens[index][0], 0)) >= minimum:
            operator = tokens[index][0]
            index += 1
            offset = tokens[index][1]
            # Powers bind right to left, even across a unary sign.
            right = parse(
                priority if operator in ("^", "**") else priority + 1, depth + 1
            )
            try:
                value = calculate(operator, value, right)
            except CalculationError as exc:
                raise ExpressionError(str(exc), offset, 1) from exc
        return value

    value = parse(1, 0)
    if tokens[index][0]:
        raise ExpressionError("Expected an operator.", tokens[index][1])
    return value
