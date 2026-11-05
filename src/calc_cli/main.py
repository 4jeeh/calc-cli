"""CLI entry point and interactive execution loop for calc-cli."""

from __future__ import annotations

import argparse
import sys
from rich.console import Console

from calc_cli.core import DivisionByZeroError, calculate
from calc_cli.history import CalculationHistory
from calc_cli.ui import CALC_THEME, CalculatorUI

KEY_TO_OPERATOR: dict[str, str] = {
    "1": "+",
    "+": "+",
    "add": "+",
    "2": "-",
    "-": "-",
    "sub": "-",
    "3": "*",
    "*": "*",
    "mul": "*",
    "4": "/",
    "/": "/",
    "div": "/",
    "5": "^",
    "^": "^",
    "pow": "^",
    "6": "%",
    "%": "%",
    "mod": "%",
}


def _configure_utf8_streams() -> None:
    """Ensure stdout/stderr use UTF-8 encoding on Windows terminals."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8")
            except Exception:
                pass


def resolve_operator(choice: str) -> str | None:
    """Map user menu selection or operator symbol to canonical operator string."""
    return KEY_TO_OPERATOR.get(choice.strip().lower())


def run_interactive_session(console: Console | None = None) -> None:
    """Launch the interactive Rich TUI calculator loop."""
    _configure_utf8_streams()
    ui = CalculatorUI(console=console)
    history = CalculationHistory()

    ui.show_banner()
    ui.show_menu(last_result=history.last_result)

    while True:
        try:
            choice = ui.prompt_choice()
        except (EOFError, KeyboardInterrupt):
            ui.show_info("Thank you for using calc-cli! Goodbye.")
            break

        normalized = choice.lower()

        if normalized in ("q", "quit", "exit"):
            ui.show_info("Thank you for using calc-cli! Goodbye.")
            break

        if normalized in ("h", "hist", "history"):
            ui.show_history(history)
            continue

        if normalized in ("c", "clear"):
            history.clear()
            ui.show_info("Session history and 'ans' memory cleared.")
            continue

        if normalized in ("m", "menu", "help", "?"):
            ui.show_menu(last_result=history.last_result)
            continue

        operator = resolve_operator(normalized)
        if operator is None:
            ui.show_error(
                f"Unrecognized command '{choice}'. Use 1-6, +, -, *, /, ^, %, H, C, or Q."
            )
            continue

        try:
            operand_a = ui.prompt_operand("first number", last_result=history.last_result)
            operand_b = ui.prompt_operand("second number", last_result=history.last_result)
            result = calculate(operator, operand_a, operand_b)
        except DivisionByZeroError as exc:
            ui.show_error(str(exc))
            continue
        except ValueError as exc:
            ui.show_error(str(exc))
            continue
        except (EOFError, KeyboardInterrupt):
            ui.show_info("Thank you for using calc-cli! Goodbye.")
            break

        record = history.add_entry(operand_a, operator, operand_b, result)
        ui.show_result(record)


def run_demo_session(console: Console | None = None) -> None:
    """Run an automated showcase demonstrating UI panels, operations, zero-guard, and history."""
    _configure_utf8_streams()
    ui = CalculatorUI(console=console)
    history = CalculationHistory()

    ui.show_banner()
    ui.show_menu()

    demo_steps: list[tuple[str, float, float]] = [
        ("+", 128, 256),
        ("*", 384, 2.5),
        ("^", 2, 10),
        ("/", 1024, 0),  # Triggers DivisionByZeroError guard
        ("%", 1024, 300),
    ]

    for operator, a, b in demo_steps:
        ui.console.print(
            f"\n[bold bright_cyan]❯[/] [bold white]Executing:[/] "
            f"[spring_green2]{a:g} {operator} {b:g}[/]"
        )
        try:
            result = calculate(operator, a, b)
            record = history.add_entry(a, operator, b, result)
            ui.show_result(record)
        except DivisionByZeroError as exc:
            ui.show_error(str(exc))

    ui.console.print("\n[bold bright_cyan]❯[/] [bold white]Inspecting Session History (H):[/]")
    ui.show_history(history)
    ui.show_info("Thank you for using calc-cli! Demo session completed.")


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser for calc-cli."""
    parser = argparse.ArgumentParser(
        prog="calc-cli",
        description="A sleek, interactive CLI calculator crafted with Python.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run a non-interactive live showcase of calc-cli TUI components and features.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Main entry point for calc-cli."""
    _configure_utf8_streams()
    parser = build_parser()
    args = parser.parse_args(argv)
    console = Console(theme=CALC_THEME, legacy_windows=False)

    if args.demo:
        run_demo_session(console=console)
        return 0

    run_interactive_session(console=console)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
