"""Session calculation history tracking for calc-cli."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from calc_cli.core import format_number


@dataclass(frozen=True)
class CalculationRecord:
    """Immutable record representing a single completed calculation."""

    index: int
    operand_a: float
    operator: str
    operand_b: float
    result: float
    timestamp: str

    @property
    def expression(self) -> str:
        """Return a formatted human-readable equation string."""
        lhs = f"{format_number(self.operand_a)} {self.operator} {format_number(self.operand_b)}"
        return f"{lhs} = {format_number(self.result)}"


class CalculationHistory:
    """In-memory session store for completed calculations."""

    def __init__(self) -> None:
        self._entries: list[CalculationRecord] = []

    def add_entry(
        self,
        operand_a: float,
        operator: str,
        operand_b: float,
        result: float,
    ) -> CalculationRecord:
        """Record a new calculation in the current session history."""
        record = CalculationRecord(
            index=len(self._entries) + 1,
            operand_a=float(operand_a),
            operator=operator,
            operand_b=float(operand_b),
            result=float(result),
            timestamp=datetime.now().strftime("%H:%M:%S"),
        )
        self._entries.append(record)
        return record

    def get_entries(self) -> list[CalculationRecord]:
        """Return a shallow copy of all recorded calculation entries."""
        return list(self._entries)

    @property
    def last_result(self) -> float | None:
        """Return the most recent calculation result, or None if history is empty."""
        if not self._entries:
            return None
        return self._entries[-1].result

    def clear(self) -> None:
        """Clear all recorded calculations for the active session."""
        self._entries.clear()

    def __len__(self) -> int:
        return len(self._entries)
