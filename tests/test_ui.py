from io import StringIO

import pytest
from rich.console import Console

from calc_cli.history import CalculationHistory
from calc_cli.ui import CALC_THEME, CalculatorUI


@pytest.mark.parametrize("width", [40, 60, 80, 120])
@pytest.mark.parametrize("color", [True, False])
def test_banner_help_result_and_error_fit_terminal(width, color):
    log = StringIO()
    console = Console(
        file=log,
        width=width,
        height=24,
        theme=CALC_THEME,
        force_terminal=color,
        color_system="truecolor" if color else None,
        no_color=not color,
        legacy_windows=False,
    )
    ui = CalculatorUI(console)
    ui.show_banner()
    ui.show_help()
    ui.show_result(100)
    ui.show_error("Cannot divide by zero.", "42 / 0", 5)
    text = log.getvalue()
    assert "calc-cli" in text and "history" in text
    assert "100" in text and "Cannot divide by zero." in text
    assert ("\x1b" in text) == color
    if not color:
        assert max(map(len, text.splitlines())) <= width
        assert "42 / 0\n         ^" in text


def test_history_with_entries_and_empty_state():
    output = StringIO()
    ui = CalculatorUI(
        Console(file=output, width=40, theme=CALC_THEME, color_system=None)
    )
    history = CalculationHistory()
    ui.show_history(history)
    assert "No calculations" in output.getvalue()
    history.add_entry(12, "*", 12, 144)
    ui.show_history(history)
    assert "12 * 12 = 144" in output.getvalue()
