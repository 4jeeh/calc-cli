from decimal import Decimal, localcontext

import pytest

from calc_cli.core import format_number
from calc_cli.expression import ExpressionError, evaluate


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("2 + 3 * 4", "14"),
        (" (2 + 3) * 4 ", "20"),
        ("2 ** 3 ^ 2", "512"),
        ("-2^2", "-4"),
        ("(-2)^2", "4"),
        ("2^-3", "0.125"),
        ("2--3", "5"),
        ("-5 + +10", "5"),
        ("0.000001 * 1000000", "1"),
        ("1e-324 * 10", "1e-323"),
        ("1e308 * 10", "1e+309"),
        ("1.5E+2 / .5", "300"),
        ("18 / 3 / 2", "3"),
        ("20 - 5 - 2", "13"),
        ("1. + .1", "1.1"),
        ("10^1000", "1e+1000"),
        ("9^.5", "3"),
        ("0.1 + 0.2 - 0.3", "0"),
        ("(2*(3+(4%3)))", "8"),
        ("1e100 % 3", "1"),
        ("5 % -3", "-1"),
        ("ANS + 2", "9"),
    ],
)
def test_grammar(text, expected):
    assert format_number(evaluate(text, Decimal(7))) == expected


@pytest.mark.parametrize(
    "source",
    [
        "",
        "  ",
        "nan",
        "-Infinity",
        "inf",
        "1..2",
        "2(3)",
        "2 3",
        "1e+",
        "3 // 4",
        "ans.__class__",
        "print(1)",
        "[1]",
        "1;2",
        "1,2",
        "()",
        "(3",
        "4)",
        "2+",
        "*4",
        "3***2",
        "9" * 1025,
        "1+" * 129 + "1",
        "(" * 65 + "1" + ")" * 65,
        "-" * 65 + "1",
        "2^" * 65 + "1",
    ],
)
def test_reject_unsupported_or_excessive_input(source):
    with pytest.raises(ExpressionError) as caught:
        evaluate(source)
    assert caught.value.status == 2


@pytest.mark.parametrize(
    ("source", "offset"),
    [
        ("2 + )", 4),
        ("1/0", 2),
        ("0%0", 2),
        ("ans", 0),
        ("1e10000", 0),
        ("1e-10000", 0),
        ("0^-1", 2),
        ("(-1)^.5", 5),
        ("10^10001", 3),
        ("10^9999*10", 8),
        ("1e-9999/10", 8),
        ("1e99999999999999999999999999999", 0),
    ],
)
def test_error_offsets(source, offset):
    with pytest.raises(ExpressionError) as caught:
        evaluate(source)
    assert caught.value.offset == offset
    assert caught.value.status == (2 if source == "2 + )" else 1)


def test_round_only_for_display():
    with localcontext() as context:
        context.prec = 2
        value = evaluate("1/3")
        assert format_number(value, 6) == "0.333333"
        assert format_number(evaluate("ans * 3", value), 6) == "1"
        assert format_number(evaluate("1.245"), 3) == "1.24"
        assert format_number(evaluate("1.255"), 3) == "1.26"
        assert format_number(evaluate("-0")) == "0"
