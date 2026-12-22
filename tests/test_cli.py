import os
import subprocess
import sys
import sysconfig
from pathlib import Path

import pytest

from calc_cli import __version__


def invoke(*args, data="", module=False):
    exe = Path(sysconfig.get_path("scripts"))
    if os.name != "nt":
        exe = exe / "calc-cli"
    else:
        exe = exe / "calc-cli.exe"
    command = [sys.executable, "-m", "calc_cli"] if module else [str(exe)]
    return subprocess.run(
        [*command, *args],
        input=data,
        capture_output=True,
        encoding="utf-8",
        timeout=10,
        env={**os.environ, "FORCE_COLOR": "1", "PYTHONUTF8": "1"},
    )


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (("12 + 8",), "20"),
        (("-5 * -4",), "20"),
        (("-(10 + 5) * 3",), "-45"),
        (("--precision", "6", "1 / 3"), "0.333333"),
        (("--no-color", "0.1 + 0.2"), "0.3"),
        (("999999999999999999 + 2",), "1000000000000000001"),
        (("0.3 % 0.1",), "0"),
        (("--version",), f"calc-cli {__version__}"),
    ],
)
def test_command_returns_only_result(args, expected):
    result = invoke(*args)
    assert (result.returncode, result.stdout, result.stderr) == (0, expected + "\n", "")


def test_pipe_to_module():
    result = invoke(data="100 / 4\n", module=True)
    assert (result.returncode, result.stdout, result.stderr) == (0, "25\n", "")


@pytest.mark.parametrize(
    ("args", "status"),
    [
        (("10 / 0",), 1),
        (("0 ^ -1",), 1),
        (("(-1) ^ 0.5",), 1),
        (("2 + )",), 2),
        (("--precision", "29", "1"), 2),
        (("--precision", "0", "1"), 2),
        (("--unknown",), 2),
        ((), 2),
    ],
)
def test_failures_are_scriptable(args, status):
    result = invoke(*args)
    assert result.returncode == status
    assert not result.stdout and result.stderr
    assert "Traceback" not in result.stderr and "\x1b" not in result.stderr


def test_help():
    result = invoke("--help")
    assert result.returncode == 0 and "--precision" in result.stdout
    assert not result.stderr and "\x1b" not in result.stdout


def test_pipe_rejects_excess_input():
    result = invoke(data="1" * 2000)
    assert result.returncode == 2 and not result.stdout


def test_demo_no_color():
    result = invoke("--demo", "--no-color")
    assert result.returncode == 0 and "ans" in result.stdout
    assert "\x1b" not in result.stdout


@pytest.mark.parametrize(
    ("args", "position"),
    [
        (("  2 + )",), 7),
        (("-5 / 0",), 6),
    ],
)
def test_error_column_respects_original_input(args, position):
    result = invoke(*args)
    assert f"column {position}:" in result.stderr


def test_double_unary_minus():
    assert invoke("--2").stdout == "2\n"


def test_file_redirection(tmp_path):
    target = tmp_path / "number.txt"
    with target.open("wb") as stream:
        process = subprocess.run(
            [sys.executable, "-m", "calc_cli", "1 / 4"],
            stdout=stream,
            stderr=subprocess.PIPE,
            timeout=10,
        )
    assert process.returncode == 0 and not process.stderr
    assert target.read_text() == "0.25\n"


def test_no_color_environment(monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    result = invoke("--demo")
    assert "\x1b" not in result.stdout and "calc>" in result.stdout
