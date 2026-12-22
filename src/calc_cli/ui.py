"""Line-oriented terminal output. All user input is rendered as literal text."""

from __future__ import annotations

import os

from rich.console import Console
from rich.text import Text
from rich.theme import Theme

from calc_cli import __version__
from calc_cli.core import ALIASES, PRECISION, Number, format_number
from calc_cli.history import CalculationHistory

CALC_THEME = Theme(
    {
        "prompt": "bold cyan",
        "operator": "cyan",
        "result": "bold spring_green2",
        "secondary": "grey70",
        "warning": "yellow",
        "error": "bold red",
    }
)


def make_console(no_color: bool, *, stderr: bool = False) -> Console:
    plain = no_color or "NO_COLOR" in os.environ
    return Console(
        theme=CALC_THEME,
        stderr=stderr,
        highlight=False,
        markup=False,
        color_system=None if plain else "auto",
        no_color=plain,
    )


class CalculatorUI:
    def __init__(
        self,
        console: Console,
        precision: int = PRECISION,
        errors: Console | None = None,
    ):
        self.console = console
        self.errors = errors or console
        self.precision = precision

    def show_banner(self) -> None:
        self.console.print(
            Text.assemble(("calc-cli", "prompt"), (f"  {__version__}", "secondary"))
        )
        self.console.print(Text("Type an expression or 'help'.\n", "secondary"))

    def prompt(self, label: str = "calc> ") -> str:
        return self.console.input(Text(label, style="prompt")).strip()

    def show_help(self) -> None:
        self.console.print(Text("Operators", style="prompt"))
        self.console.print(Text("  +  -  *  /  %  ^  **  ( )", style="operator"))
        self.console.print(Text("\nCommands", style="prompt"))
        for name, description in (
            ("ans", "Last result"),
            ("history", "Show calculations"),
            ("clear", "Clear history and ans"),
            ("menu", "Step-by-step calculation"),
            ("help", "Show this reference"),
            ("quit", "Exit (or type exit)"),
        ):
            self.console.print(
                Text.assemble((f"  {name:<10}", "operator"), description)
            )
        self.console.print(Text("\nExamples", style="prompt"))
        self.console.print(Text("  (10 + 5) / 3\n  ans * 2"))

    def show_menu(self) -> None:
        for key, (name, symbol) in enumerate(ALIASES.items(), 1):
            self.console.print(
                Text.assemble(
                    (f"  {key}  ", "secondary"), (symbol, "operator"), f"  {name}"
                )
            )

    def show_result(self, value: Number) -> None:
        self.console.print(
            Text.assemble(
                ("    = ", "operator"), (format_number(value, self.precision), "result")
            )
        )

    def show_history(self, history: CalculationHistory) -> None:
        if not history:
            self.info("No calculations yet.")
            return
        self.console.print(Text("History", style="prompt"))
        for entry in history.get_entries():
            self.console.print(
                Text.assemble(
                    (f"  {entry.index:>3}  ", "secondary"),
                    entry.source,
                    (" = ", "operator"),
                    (format_number(entry.result, self.precision), "result"),
                )
            )

    def show_error(self, message: str, source: str = "", offset: int = 0) -> None:
        if source:
            width = max(1, self.errors.width - 5)
            start = max(0, offset - width + 1)
            self.errors.print(Text("    " + source[start : start + width]))
            self.errors.print(Text(" " * (4 + offset - start) + "^", style="error"))
        self.errors.print(Text.assemble(("Error: ", "error"), message))

    def info(self, message: str, *, warning: bool = False) -> None:
        self.console.print(Text(message, style="warning" if warning else "secondary"))
