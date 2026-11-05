"""Pure mathematical logic and zero-division guards for calc-cli."""

from __future__ import annotations

from typing import Callable


class DivisionByZeroError(ZeroDivisionError):
    """Raised when attempting to divide or compute modulo by zero."""


def add(a: float, b: float) -> float:
    """Return the sum of two numbers."""
    return float(a + b)


def subtract(a: float, b: float) -> float:
    """Return the difference of two numbers."""
    return float(a - b)


def multiply(a: float, b: float) -> float:
    """Return the product of two numbers."""
    return float(a * b)


def divide(a: float, b: float) -> float:
    """Return the quotient of two numbers, guarding against division by zero."""
    if b == 0:
        raise DivisionByZeroError("Cannot divide by zero.")
    return float(a / b)


def power(a: float, b: float) -> float:
    """Return `a` raised to the power of `b`."""
    return float(a**b)


def modulo(a: float, b: float) -> float:
    """Return the remainder of `a` divided by `b`, guarding against zero divisor."""
    if b == 0:
        raise DivisionByZeroError("Cannot perform modulo by zero.")
    return float(a % b)


OPERATIONS: dict[str, tuple[str, Callable[[float, float], float]]] = {
    "+": ("Addition", add),
    "-": ("Subtraction", subtract),
    "*": ("Multiplication", multiply),
    "/": ("Division", divide),
    "^": ("Exponentiation", power),
    "%": ("Modulo", modulo),
}


def calculate(operator: str, a: float, b: float) -> float:
    """Dispatch and execute a binary arithmetic operation."""
    if operator not in OPERATIONS:
        raise ValueError(f"Unsupported operator: '{operator}'")
    _, func = OPERATIONS[operator]
    return func(a, b)


def format_number(value: float) -> str:
    """Format a floating-point value cleanly, stripping redundant '.0' on integers."""
    if value == 0:
        return "0"
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.10g}"
