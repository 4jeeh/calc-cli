"""Unit tests for calc_cli.core pure mathematical logic and edge cases."""

import pytest

from calc_cli.core import (
    DivisionByZeroError,
    add,
    calculate,
    divide,
    format_number,
    modulo,
    multiply,
    power,
    subtract,
)


def test_addition_with_positive_and_negative_numbers():
    """Verify addition handles positive, negative, and zero values accurately."""
    assert add(10, 5) == 15
    assert add(-7.5, 2.5) == -5.0
    assert add(0, 0) == 0


def test_subtraction_with_integers_and_floats():
    """Verify subtraction handles standard and negative results."""
    assert subtract(20, 8) == 12
    assert subtract(5, 12) == -7
    assert subtract(-3.5, -1.5) == -2.0


def test_multiplication_including_zero_and_negatives():
    """Verify multiplication across positive, negative, and zero operands."""
    assert multiply(6, 7) == 42
    assert multiply(-4, 5) == -20
    assert multiply(999.99, 0) == 0


def test_division_returns_accurate_quotient():
    """Verify standard and decimal division."""
    assert divide(20, 4) == 5.0
    assert divide(7, 2) == 3.5
    assert divide(-15, 3) == -5.0


def test_division_by_zero_raises_custom_error():
    """Verify division by zero raises DivisionByZeroError with clear English message."""
    with pytest.raises(DivisionByZeroError, match="Cannot divide by zero"):
        divide(42, 0)

    with pytest.raises(DivisionByZeroError, match="Cannot divide by zero"):
        divide(0, 0.0)


def test_power_and_modulo_operations():
    """Verify exponentiation and modulo operations including modulo-by-zero guard."""
    assert power(2, 8) == 256.0
    assert power(9, 0.5) == 3.0
    assert modulo(17, 5) == 2.0

    with pytest.raises(DivisionByZeroError, match="Cannot perform modulo by zero"):
        modulo(10, 0)


def test_calculate_dispatcher_and_invalid_operator():
    """Verify calculate() dispatches valid operators and rejects unknown operators."""
    assert calculate("+", 12, 8) == 20
    assert calculate("-", 12, 8) == 4
    assert calculate("*", 12, 8) == 96
    assert calculate("/", 12, 4) == 3.0
    assert calculate("^", 3, 3) == 27
    assert calculate("%", 14, 5) == 4

    with pytest.raises(ValueError, match="Unsupported operator"):
        calculate("$", 1, 2)


def test_format_number_strips_trailing_zero_on_whole_floats():
    """Verify format_number outputs clean integers for whole floats and preserves decimals."""
    assert format_number(42.0) == "42"
    assert format_number(-0.0) == "0"
    assert format_number(3.14159) == "3.14159"


@pytest.mark.parametrize(
    ("op", "left", "right", "expected"),
    [
        ("+", 0.1, 0.2, "0.3"),
        ("%", 0.3, 0.1, "0"),
        ("%", -5, 3, "1"),
        ("%", 5, -3, "-1"),
        ("+", 999999999999999999, 2, "1000000000000000001"),
        ("^", 0, 0, "1"),
        ("/", 1, 3, "0.3333333333333333333333333333"),
    ],
)
def test_decimal_engine(op, left, right, expected):
    from decimal import Decimal

    assert calculate(op, left, right) == Decimal(expected)


@pytest.mark.parametrize(
    ("a", "b"), [(0, -1), (-1, 0.5), (10, 10001), (float("nan"), 0), (float("inf"), 2)]
)
def test_invalid_real_power(a, b):
    with pytest.raises(ValueError):
        power(a, b)
