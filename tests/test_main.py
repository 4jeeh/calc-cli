import sys
from io import StringIO

import pytest
from rich.console import Console

from calc_cli.interactive import (
    resolve_operator,
    run_demo_session,
    run_interactive_session,
)
from calc_cli.main import main
from calc_cli.ui import CALC_THEME


def session(monkeypatch, *steps, width=80, precision=28):
    entries = iter(steps)

    def read(*args):
        entry = next(entries)
        if isinstance(entry, BaseException):
            raise entry
        return entry

    monkeypatch.setattr("builtins.input", read)
    output = StringIO()
    console = Console(
        file=output, theme=CALC_THEME, width=width, height=30, color_system=None
    )
    run_interactive_session(console=console, precision=precision)
    return output.getvalue()


def test_resolve_operator_maps_keys_and_symbols():
    assert [resolve_operator(str(key)) for key in range(1, 7)] == list("+-*/^%")
    assert resolve_operator("+") == "+"
    assert resolve_operator("invalid") is None


def test_interactive_session_handles_calculations_history_and_zero_division(
    monkeypatch,
):
    output = session(monkeypatch, "menu", "1", "10", "5", "/", "ans", "0", "H", "Q")
    assert "10 + 5 = 15" in output
    assert "Cannot divide by zero." in output
    assert "History" in output


def test_demo_session_executes_showcase_and_renders_all_components():
    buffer = StringIO()
    console = Console(file=buffer, theme=CALC_THEME, width=90, color_system=None)
    run_demo_session(console=console)
    output = buffer.getvalue()
    assert "calc-cli" in output
    assert "ans" in output
    assert "Cannot divide by zero." in output
    assert "History" in output


@pytest.mark.parametrize("width", [40, 60, 80, 120])
def test_result_survives_error_and_cancel(monkeypatch, width):
    out = session(
        monkeypatch,
        "",
        "0.1 + 0.2",
        "0 ^ -1",
        "(-1)^.5",
        "ans - 0.3",
        "add",
        "ans",
        KeyboardInterrupt(),
        "ans",
        "history",
        "clear",
        "ans",
        "exit",
        width=width,
    )
    assert "0.1 + 0.2 = 0.3" in out and "ans - 0.3 = 0" in out
    assert "No previous result" in out
    assert out.count("= 0\n") >= 3
    assert "..." not in out and "…" not in out


def test_display_precision_is_not_session_precision(monkeypatch):
    out = session(monkeypatch, "1 / 3", "ans * 3", "history", "quit", precision=4)
    assert "1 / 3 = 0.3333\n" in out and "ans * 3 = 1\n" in out


def test_legacy_aliases_and_signed_operands(monkeypatch):
    out = session(
        monkeypatch,
        "?",
        "2",
        "pow",
        "-2",
        "ans",
        "mul",
        "3",
        "ans",
        "hist",
        "c",
        "h",
        "q",
    )
    assert "= 4\n" in out and "= 12\n" in out
    assert "No calculations" in out


@pytest.mark.parametrize(
    "steps", [(EOFError(),), ("+", "12", EOFError()), (KeyboardInterrupt(), "exit")]
)
def test_clean_interrupt_or_eof(monkeypatch, steps):
    assert "calc>" in session(monkeypatch, *steps)


def test_invalid_guided_operand_preserves_result(monkeypatch):
    out = session(
        monkeypatch, "3", "add", "1", "", "div", "1", "0", "ans", "reset", "h", "exit"
    )
    assert out.count("= 3\n") == 2 and "No calculations" in out


def test_invalid_menu_key_returns_to_prompt(monkeypatch):
    out = session(monkeypatch, "m", "9", "5 + 6", "q")
    assert "Error" in out and "= 11" in out


def test_terminal_dispatch(monkeypatch, capsys):
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    steps = iter(["1+2", "1/0", "clear", "quit"])
    monkeypatch.setattr("builtins.input", lambda *args: next(steps))
    assert main(["--no-color"]) == 0
    output = capsys.readouterr()
    assert "= 3" in output.out and "Cannot divide" in output.err
    assert "\x1b" not in output.out + output.err
