"""Real decimal arithmetic shared by the expression and guided modes."""

from __future__ import annotations

from decimal import (
    ROUND_HALF_EVEN,
    Context,
    Decimal,
    DecimalException,
    Subnormal,
    localcontext,
)
from typing import Union

Number = Union[int, float, Decimal]
PRECISION = 28
MAX_EXPONENT = 9999
MAX_POWER = 10000
OPERATORS = ("+", "-", "*", "/", "^", "%")
ALIASES = dict(zip(("add", "sub", "mul", "div", "pow", "mod"), OPERATORS))


class CalculationError(ValueError):
    """The input has no supported real result."""


class DivisionByZeroError(CalculationError, ZeroDivisionError):
    """Division or modulo by zero."""


def _context() -> Context:
    context = Context(
        prec=PRECISION, rounding=ROUND_HALF_EVEN, Emin=-MAX_EXPONENT, Emax=MAX_EXPONENT
    )
    context.traps[Subnormal] = True
    return context


def decimal_value(value: Number | str) -> Decimal:
    try:
        number = value if isinstance(value, Decimal) else Decimal(str(value))
        if not number.is_finite():
            raise CalculationError("Enter a finite number.")
        return _context().plus(number)
    except DecimalException as exc:
        raise CalculationError("Number outside the supported range.") from exc


def calculate(operator: str, a: Number, b: Number) -> Decimal:
    left, right = decimal_value(a), decimal_value(b)
    try:
        with localcontext(_context()) as context:
            if operator == "+":
                return left + right
            if operator == "-":
                return left - right
            if operator == "*":
                return left * right
            if operator == "/":
                if not right:
                    raise DivisionByZeroError("Cannot divide by zero.")
                return left / right
            if operator == "%":
                if not right:
                    raise DivisionByZeroError("Cannot perform modulo by zero.")
                # Decimal remainder requires enough digits for the integer quotient.
                with localcontext(context) as wide:
                    wide.prec += max(0, left.adjusted() - right.adjusted())
                    remainder = left % right
                    if remainder and remainder.is_signed() != right.is_signed():
                        remainder += right
                return +remainder
            if operator in ("^", "**"):
                if abs(right) > MAX_POWER:
                    raise CalculationError(
                        f"Power must be between -{MAX_POWER} and {MAX_POWER}."
                    )
                if not right:
                    return Decimal(1)
                if not left and right < 0:
                    raise CalculationError("Zero cannot have a negative power.")
                if left < 0 and right != right.to_integral_value():
                    raise CalculationError("A negative base requires an integer power.")
                return left**right
    except DecimalException as exc:
        raise CalculationError("Result outside the supported range.") from exc
    raise ValueError(f"Unsupported operator: '{operator}'")


def add(a: Number, b: Number) -> Decimal:
    return calculate("+", a, b)


def subtract(a: Number, b: Number) -> Decimal:
    return calculate("-", a, b)


def multiply(a: Number, b: Number) -> Decimal:
    return calculate("*", a, b)


def divide(a: Number, b: Number) -> Decimal:
    return calculate("/", a, b)


def power(a: Number, b: Number) -> Decimal:
    return calculate("^", a, b)


def modulo(a: Number, b: Number) -> Decimal:
    return calculate("%", a, b)


def format_number(value: Number, precision: int = PRECISION) -> str:
    """Round for display only, preserving integer zeros and avoiding huge strings."""
    if not 1 <= precision <= PRECISION:
        raise ValueError(f"Precision must be between 1 and {PRECISION}.")
    number = decimal_value(value)
    if not number:
        return "0"
    with localcontext(Context(prec=precision, rounding=ROUND_HALF_EVEN)):
        rounded = number.normalize()
        if -6 <= rounded.adjusted() < PRECISION:
            return format(rounded, "f")
        return format(rounded, "e")
