"""The committed command reference is Cyclopts' rendering of the current command tree."""

import subprocess
import sys
from pathlib import Path

from ethos.adapters.repo.runtime.interpreter import PYTHON_FLAGS
from ethos.surface.cli.reference import PAGE
from ethos.surface.cli.reference import WRITER

ROOT = Path(__file__).resolve().parents[2]
# A fresh process, as the writer is: Cyclopts lists commands in the order they were declared, and a
# test that ran one word earlier in this process declared that word's commands first.
_RENDER = "import sys; from ethos.surface.cli.reference import render; sys.stdout.write(render())"


def test_command_reference_is_the_rendering_of_the_command_tree() -> None:
    """A catalog change without a regenerated page fails here, naming the command that writes it."""
    rendered = subprocess.run(
        [sys.executable, *PYTHON_FLAGS, "-c", _RENDER],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
        timeout=60,
    ).stdout
    committed = (ROOT / PAGE).read_text(encoding="utf-8")
    assert committed == rendered, f"{PAGE} is not the current command tree; run `{WRITER}`"
