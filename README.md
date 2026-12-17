<div align="center">

<h1>calc-cli</h1>

<p>
  Interactive terminal calculator written in Python with a Rich TUI, session history, result chaining, and zero-division guards.
</p>

<p>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Version-1.0.0-0F172A?style=flat-square" alt="Version 1.0.0" /></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.9+" /></a>
  <a href="https://github.com/Textualize/rich"><img src="https://img.shields.io/badge/UI-Rich_TUI-00BFA5?style=flat-square" alt="Rich TUI" /></a>
  <a href="#testing"><img src="https://img.shields.io/badge/pytest-15_passed-16A34A?style=flat-square&logo=pytest&logoColor=white" alt="pytest 15 passed" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-15803D?style=flat-square" alt="License MIT" /></a>
</p>

<p>
  <a href="#features">Features</a> &middot;
  <a href="#commands-and-shortcuts">Commands</a> &middot;
  <a href="#tech-stack">Tech Stack</a> &middot;
  <a href="#quickstart">Quickstart</a> &middot;
  <a href="#testing">Testing</a> &middot;
  <a href="#project-structure">Project Structure</a> &middot;
  <a href="#license">License</a>
</p>

</div>

`calc-cli` is a modular command-line calculator built around four focused Python modules: pure arithmetic primitives (`core.py`), immutable session history (`history.py`), terminal presentation with `rich` (`ui.py`), and an interactive loop with a non-interactive `--demo` mode (`main.py`).

## Features

- Six arithmetic operations (`+`, `-`, `*`, `/`, `^`, `%`) mapped to numeric menu keys, symbols, and short command names (`add`, `sub`, `mul`, `div`, `pow`, `mod`).
- Typed `DivisionByZeroError` guards for division and modulo operations, paired with input validation for non-numeric entries.
- Session history stored as immutable `CalculationRecord` entries with timestamps, rendered in a formatted table on demand.
- Result chaining via the `ans` keyword, allowing either operand to reuse the previous calculation's output.
- High-contrast dark, cyan, and emerald terminal styling powered by `rich`, with automatic UTF-8 stream reconfiguration on Windows consoles.
- Non-interactive `--demo` flag to preview the full TUI layout and sample calculations without typing into the prompt.

## Commands and Shortcuts

| Menu Key | Shortcuts | Operation | Behavior |
| :--- | :--- | :--- | :--- |
| `1` | `+`, `add` | Addition | Computes `a + b` |
| `2` | `-`, `sub` | Subtraction | Computes `a - b` |
| `3` | `*`, `mul` | Multiplication | Computes `a * b` |
| `4` | `/`, `div` | Division | Computes `a / b` with zero-division guard |
| `5` | `^`, `pow` | Exponentiation | Computes `a ** b` |
| `6` | `%`, `mod` | Modulo | Computes `a % b` with zero-division guard |
| `H` | `hist`, `history` | Session History | Prints the timestamped calculation table |
| `C` | `clear` | Clear History | Empties session history and resets `ans` |
| `M` | `menu`, `help`, `?` | Show Menu | Displays the command reference table again |
| `Q` | `exit`, `quit` | Quit | Exits the interactive loop cleanly |

Type `ans` at either operand prompt to substitute the last calculated result.

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| Language | Python `>=3.9` |
| Terminal UI | `rich >=13.0.0` |
| Packaging | PEP 621 (`pyproject.toml`, `setuptools >=61.0`) |
| Testing & Formatting | `pytest >=8.0.0`, `black >=24.0.0` (line length 88) |

## Quickstart

Clone the repository, install the package in editable mode, and launch the CLI:

```bash
git clone https://github.com/4jeeh/calc-cli.git
cd calc-cli
pip install -e ".[dev]"
calc-cli
```

To run the non-interactive TUI preview:

```bash
python -m calc_cli.main --demo
```

## Testing

The test suite covers arithmetic functions, zero-division handling, history records, CLI dispatch, and Rich output rendering across four modules (`15 passed` under `pytest`):

| Test File | Coverage | Cases |
| :--- | :--- | :---: |
| `tests/test_core.py` | Arithmetic operations and `DivisionByZeroError` edge cases | 8 |
| `tests/test_history.py` | Immutable `CalculationRecord` entries, `ans` state, and reset | 2 |
| `tests/test_main.py` | Operator resolution, interactive loop, and `--demo` flow | 3 |
| `tests/test_ui.py` | Rich panels, tables, and formatted output rendering | 2 |

Run the suite from the repository root:

```bash
pytest
```

## Project Structure

```text
calc-cli/
├── src/
│   └── calc_cli/
│       ├── __init__.py   # Package metadata and version
│       ├── core.py       # Pure arithmetic operations and DivisionByZeroError
│       ├── history.py    # Immutable CalculationRecord and session history manager
│       ├── ui.py         # Rich theme, panels, and table rendering
│       └── main.py       # CLI entrypoint, interactive loop, and --demo runner
├── tests/
│   ├── test_core.py      # Arithmetic and edge-case tests
│   ├── test_history.py   # Session history tests
│   ├── test_main.py      # CLI dispatcher and session flow tests
│   └── test_ui.py        # Rich TUI rendering tests
├── pyproject.toml        # PEP 621 metadata, console script, pytest and black config
├── requirements.txt      # Direct runtime and test dependencies
├── LICENSE               # MIT License
└── README.md
```

## License

Released under the [MIT License](LICENSE).
