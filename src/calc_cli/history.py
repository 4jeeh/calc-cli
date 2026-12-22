"""Bounded, in-memory calculation history."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from calc_cli.core import Number, decimal_value, format_number

HISTORY_LIMIT = 100


@dataclass(frozen=True)
class CalculationRecord:
    index: int
    source: str
    result: Decimal
    timestamp: str

    @property
    def expression(self) -> str:
        return f"{self.source} = {format_number(self.result)}"


class CalculationHistory:
    def __init__(self) -> None:
        self._entries: deque[CalculationRecord] = deque(maxlen=HISTORY_LIMIT)

    def record(self, source: str, result: Decimal) -> CalculationRecord:
        entry = CalculationRecord(
            index=self._entries[-1].index + 1 if self._entries else 1,
            source=source,
            result=result,
            timestamp=datetime.now().strftime("%H:%M:%S"),
        )
        self._entries.append(entry)
        return entry

    def add_entry(
        self, operand_a: Number, operator: str, operand_b: Number, result: Number
    ) -> CalculationRecord:
        source = f"{format_number(operand_a)} {operator} {format_number(operand_b)}"
        return self.record(source, decimal_value(result))

    def get_entries(self) -> list[CalculationRecord]:
        return list(self._entries)

    @property
    def last_result(self) -> Decimal | None:
        return self._entries[-1].result if self._entries else None

    def clear(self) -> None:
        self._entries.clear()

    def __len__(self) -> int:
        return len(self._entries)
