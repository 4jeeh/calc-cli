"""Interactive command handling and optional terminal line editing."""

from __future__ import annotations

from types import ModuleType

from rich.console import Console
from rich.text import Text

from calc_cli.core import (
    ALIASES,
    OPERATORS,
    PRECISION,
    CalculationError,
    calculate,
    format_number,
)
from calc_cli.expression import ExpressionError, evaluate
from calc_cli.history import HISTORY_LIMIT, CalculationHistory
from calc_cli.ui import CalculatorUI, make_console


def resolve_operator(choice: str) -> str | None:
    key = choice.strip().lower()
    if key in OPERATORS or key == "**":
        return key
    if key in ("1", "2", "3", "4", "5", "6"):
        return OPERATORS[int(key) - 1]
    return ALIASES.get(key)


def _guided(ui: CalculatorUI, history: CalculationHistory, op: str) -> None:
    left = evaluate(ui.prompt("  First> "), history.last_result)
    right = evaluate(ui.prompt("  Second> "), history.last_result)
    result = calculate(op, left, right)
    a, b = format_number(left), format_number(right)
    if left < 0 and op in ("^", "**"):
        a = f"({a})"
    history.record(f"{a} {op} {b}", result)
    ui.show_result(result)


def _expression(ui: CalculatorUI, history: CalculationHistory, source: str) -> None:
    try:
        result = evaluate(source, history.last_result)
    except ExpressionError as error:
        ui.show_error(str(error), source, error.offset)
        return
    if source.lower() != "ans":
        history.record(source, result)
    ui.show_result(result)


def _line_editor() -> ModuleType | None:
    try:
        import readline
    except ImportError:
        return None
    return readline


def run_interactive_session(
    console: Console | None = None,
    precision: int = PRECISION,
    *,
    no_color: bool = False,
) -> None:
    editor = _line_editor() if console is None else None
    ui = CalculatorUI(
        console or make_console(no_color),
        precision,
        console or make_console(no_color, stderr=True),
    )
    history = CalculationHistory()
    ui.show_banner()
    while True:
        try:
            source = ui.prompt()
            command = source.lower()
            if not command:
                continue
            if command in ("q", "quit", "exit"):
                return
            if command in ("h", "hist", "history"):
                ui.show_history(history)
            elif command in ("c", "clear", "reset"):
                history.clear()
                if editor:
                    editor.clear_history()
                ui.info("History and ans cleared.")
            elif command in ("help", "?"):
                ui.show_help()
            elif command in ("m", "menu"):
                ui.show_menu()
                op = resolve_operator(ui.prompt("  Operator> "))
                if op is None:
                    ui.show_error("Choose an operator or a key from 1 to 6.")
                else:
                    _guided(ui, history, op)
            elif command in ALIASES or command in OPERATORS or command == "**":
                _guided(ui, history, ALIASES.get(command, command))
            else:
                _expression(ui, history, source)
            if editor:
                while editor.get_current_history_length() > HISTORY_LIMIT:
                    editor.remove_history_item(0)
        except (ExpressionError, CalculationError) as error:
            ui.show_error(str(error))
        except KeyboardInterrupt:
            ui.info("\nCancelled.", warning=True)
        except EOFError:
            ui.info("")
            return


def run_demo_session(
    console: Console | None = None,
    precision: int = PRECISION,
    *,
    no_color: bool = False,
) -> None:
    ui = CalculatorUI(console or make_console(no_color), precision)
    history = CalculationHistory()
    ui.show_banner()
    for source in ("12 + 8", "ans * 3", "(10 + 5) / 3", "10 / 0"):
        ui.console.print(Text.assemble(("calc> ", "prompt"), source))
        _expression(ui, history, source)
    ui.show_history(history)
