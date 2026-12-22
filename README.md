<div align="center">

<h1>calc-cli</h1>

<p>
  Decimal calculator for interactive terminals, shell commands, and pipes with shared 28-digit arithmetic, session history, and optional Rich styling.
</p>

<p>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Version-1.1.0-0F172A?style=flat-square" alt="Version 1.1.0" /></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.9+" /></a>
  <a href="https://rich.readthedocs.io/"><img src="https://img.shields.io/badge/Rich-13%2B-7C3AED?style=flat-square" alt="Rich 13+" /></a>
  <a href="#development"><img src="https://img.shields.io/badge/Tests-133_pytest_%2B_mypy-16A34A?style=flat-square" alt="133 pytest tests and mypy strict" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-15803D?style=flat-square" alt="License MIT" /></a>
</p>

<p>
  <a href="#install">Install</a> &middot;
  <a href="#quick-start">Quick Start</a> &middot;
  <a href="#interactive-session">Interactive</a> &middot;
  <a href="#arithmetic">Arithmetic</a> &middot;
  <a href="#errors-and-exit-codes">Exit Codes</a> &middot;
  <a href="#development">Development</a> &middot;
  <a href="#license">License</a>
</p>

</div>

Calculate a quoted expression in your shell or start a terminal session and reuse the last result with `ans`. Both modes use the same decimal arithmetic.

## Install

Use Python 3.9 or later. From an activated virtual environment, run the following commands.

```sh
git clone https://github.com/4jeeh/calc-cli.git
cd calc-cli
python -m pip install .
```

The package provides `calc-cli` and `python -m calc_cli`. Rich is the only direct runtime dependency. The calculator loads it for interactive sessions and `--demo` only.

## Quick start

```console
$ calc-cli "12 + 8"
20
$ calc-cli "(10 + 5) * 3"
45
$ calc-cli --precision 6 "1 / 3"
0.333333
$ echo "100 / 4" | calc-cli
25
```

Quote the whole expression so the shell leaves parentheses and `*` intact. With no expression and redirected input, calc-cli reads one expression through EOF. A successful calculation writes just the number and a newline to stdout.

Use `--help` to list options, `--version` to check the installed version and `--demo` to preview a session. Use `--no-color` or set `NO_COLOR` to disable styling.

## Interactive session

Run `calc-cli` with both input and output connected to a terminal.

```text
calc-cli  1.1.0
Type an expression or 'help'.

calc> 12 + 8
    = 20
calc> ans * 3
    = 60
calc> 10 / 0
    10 / 0
         ^
Error: Cannot divide by zero.
calc> history
History
    1  12 + 8 = 20
    2  ans * 3 = 60
calc> ans
    = 60
calc> quit
```

| Input | Action |
| --- | --- |
| `help`, `?` | Show commands and examples |
| `ans` | Read the last successful result without adding an entry |
| `history`, `hist`, `h` | List the last 100 successful calculations in this session |
| `clear`, `reset`, `c` | Clear the calculation history and `ans` |
| `menu`, `m` | Choose an operation by key 1-6, then enter two operands |
| `quit`, `exit`, `q` | End the session |
| Ctrl+C | Cancel the current input and keep the session |
| Ctrl+D on Unix or Ctrl+Z then Enter on Windows | Send EOF to exit |

At the main prompt, a single number is a value. For guided input, type an operator on its own or use `add`, `sub`, `mul`, `div`, `pow` or `mod`. Both operand prompts accept expressions.

Use the arrow keys to edit and recall input where supported by the terminal or readline. Calc CLI keeps its calculation history in memory and writes no history file. Clearing it leaves terminal scrollback and shell history intact.

## Arithmetic

| Operators | Meaning |
| --- | --- |
| `( )` | Group an expression |
| `^`, `**` | Power, evaluated right to left |
| Unary `+`, `-` | Sign, so `-2^2` gives `-4` and `(-2)^2` gives `4` |
| `*`, `/`, `%` | Multiply, divide, modulo with the divisor's sign |
| `+`, `-` | Add, subtract |

Use a decimal point or scientific notation, for example `.25` or `1.5e-6`. Multiplication requires an explicit `*`. Only real, finite numbers are accepted. Negative bases require integer powers. The calculator defines `0^0` as `1`.

Inputs and operations use 28 significant decimal digits. Ties round to the nearest even digit. For example, `--precision 3` displays `1.245` as `1.24` and `1.255` as `1.26`. This option accepts 1-28 and changes only the display. The next calculation uses the working value of `ans`. Repeating fractions such as `1 / 3` remain approximate.

Each expression allows 1,024 characters, 256 tokens and 64 nested parsing steps. Power operands must be between −10,000 and 10,000. For nonzero numbers the exponent in normalized scientific notation must be between −9,999 and 9,999. The parser accepts only the arithmetic above and `ans`.

## Errors and exit codes

A failed calculation leaves the session and its previous result intact. In shell mode, diagnostics go to stderr with a one-based column when available.

| Exit code | Meaning |
| --- | --- |
| 0 | Success or normal session exit |
| 1 | Arithmetic error, out-of-range value or unavailable `ans` |
| 2 | Invalid arguments, invalid syntax or empty input |

## Development

From the repository root in a virtual environment, install the development tools and run the checks.

```sh
python -m pip install -e ".[dev]"
python -m pytest -q --cov=calc_cli --cov-report=term-missing
python -m ruff check .
python -m ruff format --check .
python -m mypy src
python -m build
```

The tests run the installed console script as well as the Python modules. The build writes a wheel and a source archive to `dist/`.

## License

[MIT](LICENSE)
