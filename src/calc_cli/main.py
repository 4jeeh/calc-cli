"""Command-line boundary. Plain calculations never import Rich."""

from __future__ import annotations

import argparse
import re
import sys

from calc_cli import __version__
from calc_cli.core import PRECISION, format_number
from calc_cli.expression import MAX_LENGTH, ExpressionError, evaluate


def _precision(text: str) -> int:
    value = int(text)
    if not 1 <= value <= PRECISION:
        raise argparse.ArgumentTypeError(f"use 1 to {PRECISION} significant digits")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="calc-cli",
        allow_abbrev=False,
        description="Calculate a quoted expression, read one from stdin or start a session.",
        epilog='Example: calc-cli "(10 + 5) * 3"',
    )
    if sys.version_info >= (3, 14):
        parser.color = False
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("expression", nargs="?", help="arithmetic expression in quotes")
    mode.add_argument("--demo", action="store_true", help="show a sample session")
    parser.add_argument(
        "--precision",
        type=_precision,
        default=PRECISION,
        metavar="N",
        help=f"display 1 to {PRECISION} significant digits",
    )
    parser.add_argument(
        "--no-color", action="store_true", help="disable terminal styling"
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    return parser


def _arguments(argv: list[str]) -> argparse.Namespace:
    # A leading space keeps argparse from treating "-5 * 2" as an option.
    safe = [
        " " + arg if re.match(r"^-+(?:[.0-9(+\s]|ans)", arg, re.I) else arg
        for arg in argv
    ]
    args = build_parser().parse_args(safe)
    if args.expression is not None and args.expression not in argv:
        args.expression = args.expression[1:]
    return args


def main(argv: list[str] | None = None) -> int:
    args = _arguments(sys.argv[1:] if argv is None else argv)
    source = args.expression
    if args.demo or (source is None and sys.stdin.isatty() and sys.stdout.isatty()):
        from calc_cli.interactive import run_demo_session, run_interactive_session

        run = run_demo_session if args.demo else run_interactive_session
        run(
            precision=args.precision,
            no_color=args.no_color or not sys.stdout.isatty(),
        )
        return 0
    if source is None:
        try:
            source = sys.stdin.read(MAX_LENGTH + 2)
        except UnicodeError:
            print("Error: Invalid input encoding.", file=sys.stderr)
            return 2
        except KeyboardInterrupt:
            return 130
        if source.endswith("\n"):
            source = source[:-1]
    try:
        result = evaluate(source)
    except ExpressionError as error:
        print(f"Error at column {error.offset + 1}: {error}", file=sys.stderr)
        return error.status
    print(format_number(result, args.precision))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
