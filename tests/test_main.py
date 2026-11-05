"""Unit tests for calc_cli.main CLI entry point and interactive session loop."""

from io import StringIO
from rich.console import Console

from calc_cli.main import resolve_operator, run_demo_session, run_interactive_session
from calc_cli.ui import CALC_THEME


def test_resolve_operator_maps_keys_and_symbols():
    """Verify menu numbers and operator symbols map to canonical operators."""
    assert resolve_operator("1") == "+"
    assert resolve_operator("+") == "+"
    assert resolve_operator("2") == "-"
    assert resolve_operator("3") == "*"
    assert resolve_operator("4") == "/"
    assert resolve_operator("5") == "^"
    assert resolve_operator("6") == "%"
    assert resolve_operator("invalid") is None


def test_interactive_session_handles_calculations_history_and_zero_division(monkeypatch):
    """Verify full interactive session loop with calculation, ans reuse, zero-division guard, history, and exit."""
    inputs = iter(["1", "10", "5", "4", "ans", "0", "H", "Q"])
    monkeypatch.setattr("builtins.input", lambda *_args, **_kwargs: next(inputs))

    buffer = StringIO()
    console = Console(file=buffer, theme=CALC_THEME, width=90, force_terminal=False, color_system=None)
    run_interactive_session(console=console)

    output = buffer.getvalue()
    assert "10 + 5 = 15" in output
    assert "Cannot divide by zero." in output
    assert "Session Calculation History" in output
    assert "Thank you for using calc-cli" in output


def test_demo_session_executes_showcase_and_renders_all_components():
    """Verify non-interactive demo mode runs sample calculations, zero-division guard, and history table."""
    buffer = StringIO()
    console = Console(file=buffer, theme=CALC_THEME, width=90, force_terminal=False, color_system=None)
    run_demo_session(console=console)

    output = buffer.getvalue()
    assert "CALC-CLI" in output
    assert "Navigation & Operations" in output
    assert "Cannot divide by zero." in output
    assert "Session Calculation History" in output
