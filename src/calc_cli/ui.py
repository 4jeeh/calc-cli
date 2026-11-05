"""Rich TUI layout and interactive components with a Dark/Cyan/Emerald theme."""

from __future__ import annotations

from rich import box
from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.theme import Theme

from calc_cli.core import format_number
from calc_cli.history import CalculationHistory, CalculationRecord

CALC_THEME = Theme(
    {
        "title": "bold bright_cyan",
        "subtitle": "italic spring_green3",
        "border.primary": "bright_cyan",
        "border.accent": "spring_green2",
        "border.error": "bold bright_red",
        "key": "bold spring_green2",
        "op": "bold bright_cyan",
        "desc": "grey85",
        "result": "bold spring_green1",
        "muted": "grey58",
        "error": "bold bright_red",
    }
)

MENU_COMMANDS: list[tuple[str, str, str, str]] = [
    ("1", "+", "Addition", "Compute a + b"),
    ("2", "-", "Subtraction", "Compute a - b"),
    ("3", "*", "Multiplication", "Compute a * b"),
    ("4", "/", "Division", "Compute a / b (zero-safe)"),
    ("5", "^", "Exponentiation", "Compute a ^ b"),
    ("6", "%", "Modulo", "Compute a % b (zero-safe)"),
    ("H", "hist", "Session History", "Inspect all calculations in this session"),
    ("C", "clear", "Clear History", "Reset session memory and Ans register"),
    ("Q", "exit", "Quit Application", "Exit calc-cli cleanly"),
]


def create_header_panel() -> Panel:
    """Create the cyberpunk Cyan/Emerald header banner with rounded borders."""
    title_text = Text()
    title_text.append("⚡ CALC-CLI ", style="bold bright_cyan")
    title_text.append("v1.0.0", style="bold spring_green2")
    title_text.append("\nA sleek, interactive CLI calculator crafted with Python", style="grey82")

    return Panel(
        Align.center(title_text),
        box=box.ROUNDED,
        border_style="bright_cyan",
        padding=(1, 4),
        title="[bold spring_green2]◈ CYBER-MATH ENGINE ◈[/]",
        subtitle="[grey58]Dark / Cyan / Emerald TUI[/]",
    )


def create_menu_table(last_result: float | None = None) -> Table:
    """Build the interactive operation and shortcut navigation table."""
    caption = (
        f"[muted]Tip: Type [bold spring_green2]ans[/] as an operand to reuse last result "
        f"([bold bright_cyan]{format_number(last_result)}[/])[/]"
        if last_result is not None
        else "[muted]Tip: Select by key ([bold spring_green2]1-6[/]) or operator symbol ([bold bright_cyan]+ - * / ^ %[/])[/]"
    )

    table = Table(
        title="[bold bright_cyan]Navigation & Operations[/]",
        caption=caption,
        box=box.ROUNDED,
        border_style="bright_cyan",
        header_style="bold spring_green2",
        expand=True,
        show_lines=False,
        padding=(0, 2),
    )
    table.add_column("Key", style="key", justify="center", width=6)
    table.add_column("Shortcut", style="op", justify="center", width=10)
    table.add_column("Operation", style="bold white", width=18)
    table.add_column("Description", style="desc")

    for key, shortcut, name, description in MENU_COMMANDS:
        table.add_row(f"[{key}]", shortcut, name, description)

    return table


def create_result_panel(record: CalculationRecord) -> Panel:
    """Build a rounded Emerald-bordered panel highlighting the calculation result."""
    equation = Text(justify="center")
    equation.append(f"{format_number(record.operand_a)} ", style="bold white")
    equation.append(f"{record.operator} ", style="bold bright_cyan")
    equation.append(f"{format_number(record.operand_b)} ", style="bold white")
    equation.append("= ", style="grey70")
    equation.append(f"{format_number(record.result)}", style="bold spring_green1")

    return Panel(
        Align.center(equation),
        title=f"[bold spring_green2]✔ Result #{record.index}[/]",
        subtitle=f"[grey58]Recorded at {record.timestamp}[/]",
        box=box.ROUNDED,
        border_style="spring_green2",
        padding=(1, 3),
    )


def create_error_panel(message: str) -> Panel:
    """Build a rounded neon-red error panel for invalid inputs or zero division."""
    err_text = Text()
    err_text.append("✖ Operation Error: ", style="bold bright_red")
    err_text.append(message, style="white")
    return Panel(
        err_text,
        title="[bold bright_red]⚠ Guard Triggered[/]",
        box=box.ROUNDED,
        border_style="bright_red",
        padding=(0, 2),
    )


def create_history_table(history: CalculationHistory) -> Table:
    """Build a Rich rounded table summarizing all calculations in the current session."""
    table = Table(
        title="[bold spring_green2]Session Calculation History[/]",
        box=box.ROUNDED,
        border_style="spring_green2",
        header_style="bold bright_cyan",
        expand=True,
        padding=(0, 2),
    )
    table.add_column("#", justify="right", style="key", width=5)
    table.add_column("Timestamp", justify="center", style="muted", width=12)
    table.add_column("Expression", style="white")
    table.add_column("Result", justify="right", style="result", width=16)

    entries = history.get_entries()
    if not entries:
        table.add_row(
            "-",
            "--:--:--",
            "[italic grey58]No calculations recorded in this session yet.[/]",
            "-",
        )
        return table

    for entry in entries:
        lhs = f"{format_number(entry.operand_a)} [bold bright_cyan]{entry.operator}[/] {format_number(entry.operand_b)}"
        table.add_row(
            str(entry.index),
            entry.timestamp,
            lhs,
            format_number(entry.result),
        )
    return table


class CalculatorUI:
    """High-level terminal UI controller powered by Rich."""

    def __init__(self, console: Console | None = None) -> None:
        self.console = console or Console(theme=CALC_THEME, legacy_windows=False)

    def show_banner(self) -> None:
        """Render the application banner."""
        self.console.print(create_header_panel())

    def show_menu(self, last_result: float | None = None) -> None:
        """Render the operations and shortcuts table."""
        self.console.print(create_menu_table(last_result=last_result))

    def show_result(self, record: CalculationRecord) -> None:
        """Render a formatted calculation result panel."""
        self.console.print(create_result_panel(record))

    def show_error(self, message: str) -> None:
        """Render an error alert panel."""
        self.console.print(create_error_panel(message))

    def show_history(self, history: CalculationHistory) -> None:
        """Render the session calculation history table."""
        self.console.print(create_history_table(history))

    def show_info(self, message: str) -> None:
        """Render a subtle status message."""
        self.console.print(
            Panel(
                f"[bright_cyan]ℹ[/] {message}",
                box=box.ROUNDED,
                border_style="bright_cyan",
                padding=(0, 2),
            )
        )

    def prompt_choice(self) -> str:
        """Prompt the user for an operation key or command."""
        return self.console.input(
            "\n[bold bright_cyan]❯[/] [bold white]Select operation[/] "
            "[grey58]([1-6, +, -, *, /, ^, %, H, C, Q])[/]: "
        ).strip()

    def prompt_operand(self, label: str, last_result: float | None = None) -> float:
        """Prompt the user for a numeric operand, supporting 'ans' for the last result."""
        hint = (
            f" [grey58](or 'ans' = {format_number(last_result)})[/]"
            if last_result is not None
            else ""
        )
        raw = self.console.input(
            f"  [bold spring_green2]▸[/] Enter {label}{hint}: "
        ).strip()

        if raw.lower() == "ans":
            if last_result is None:
                raise ValueError("No previous result ('ans') is available yet.")
            return last_result

        try:
            return float(raw)
        except ValueError as exc:
            raise ValueError(f"Invalid number '{raw}'. Please enter a valid numeric value.") from exc
