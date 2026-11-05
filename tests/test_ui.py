"""Unit tests for calc_cli.ui Rich TUI components."""

from rich.console import Console

from calc_cli.history import CalculationHistory
from calc_cli.ui import (
    CALC_THEME,
    create_error_panel,
    create_header_panel,
    create_history_table,
    create_menu_table,
    create_result_panel,
)


def _render_to_text(renderable) -> str:
    console = Console(theme=CALC_THEME, width=80, force_terminal=False, color_system=None)
    with console.capture() as capture:
        console.print(renderable)
    return capture.get()


def test_ui_renders_header_menu_and_result_panel():
    """Verify Rich header panel, command menu table, and calculation result panel render in English."""
    history = CalculationHistory()
    record = history.add_entry(42, "+", 58, 100)

    header_text = _render_to_text(create_header_panel())
    menu_text = _render_to_text(create_menu_table())
    result_text = _render_to_text(create_result_panel(record))
    error_text = _render_to_text(create_error_panel("Cannot divide by zero."))

    assert "CALC-CLI" in header_text
    assert "Addition" in menu_text
    assert "Division" in menu_text
    assert "42 + 58 = 100" in result_text
    assert "Cannot divide by zero." in error_text


def test_ui_renders_history_table_with_entries_and_empty_state():
    """Verify history table renders both empty state and recorded calculations."""
    history = CalculationHistory()
    empty_output = _render_to_text(create_history_table(history))
    assert "No calculations recorded" in empty_output

    history.add_entry(12, "*", 12, 144)
    populated_output = _render_to_text(create_history_table(history))
    assert "12 * 12" in populated_output
    assert "144" in populated_output
