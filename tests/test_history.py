"""Unit tests for calc_cli.history session history management."""

from calc_cli.history import CalculationHistory


def test_history_records_and_formats_calculations():
    """Verify CalculationHistory stores entries in order and tracks last_result."""
    history = CalculationHistory()
    assert len(history) == 0
    assert history.last_result is None

    record1 = history.add_entry(10, "+", 5, 15)
    record2 = history.add_entry(15, "*", 2, 30)

    assert len(history) == 2
    assert history.last_result == 30
    assert record1.index == 1
    assert record1.expression == "10 + 5 = 15"
    assert record2.index == 2
    assert record2.expression == "15 * 2 = 30"


def test_history_clear_resets_session():
    """Verify clearing history removes all entries and resets last_result."""
    history = CalculationHistory()
    history.add_entry(8, "/", 2, 4)
    assert len(history) == 1

    history.clear()
    assert len(history) == 0
    assert history.last_result is None
    assert history.get_entries() == []


def test_history_rolls_over_without_reusing_indices():
    history = CalculationHistory()
    for i in range(105):
        history.add_entry(i, "+", 1, i + 1)
    assert len(history) == 100
    assert history.get_entries()[0].index == 6
    assert history.get_entries()[-1].index == 105
    assert history.last_result == 105
