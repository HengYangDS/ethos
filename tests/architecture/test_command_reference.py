"""The committed command reference is Cyclopts' rendering of the current command tree."""

from pathlib import Path

from ethos.surface.cli.reference import PAGE
from ethos.surface.cli.reference import WRITER
from ethos.surface.cli.reference import render

ROOT = Path(__file__).resolve().parents[2]


def test_command_reference_is_the_rendering_of_the_command_tree() -> None:
    """A catalog change without a regenerated page fails here, naming the command that writes it."""
    committed = (ROOT / PAGE).read_text(encoding="utf-8")
    assert committed == render(), f"{PAGE} is not the current command tree; run `{WRITER}`"
