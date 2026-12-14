"""The reference page renders in this process, and its writer puts it under a root."""

from __future__ import annotations

import runpy
import sys
from typing import TYPE_CHECKING

from ethos.surface.cli.reference import _HEAD
from ethos.surface.cli.reference import PAGE
from ethos.surface.cli.reference import WRITER
from ethos.surface.cli.reference import main
from ethos.surface.cli.reference import render

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_render_keeps_the_page_shape_and_names_its_writer() -> None:
    """The page is the head that names the writer, then Cyclopts' rendering of the hidden tree."""
    page = render()
    assert page.startswith(_HEAD)
    body = page[len(_HEAD) :]
    assert body.startswith("## ")
    for name in ("lane", "hook", "release"):
        assert f"ethos {name}" in body
    assert WRITER in _HEAD


def test_main_writes_the_page_under_the_given_root(tmp_path: Path) -> None:
    """The writer writes what the renderer returns, into the directory the repository has."""
    (tmp_path / PAGE).parent.mkdir(parents=True)
    main(tmp_path)
    assert (tmp_path / PAGE).read_text(encoding="utf-8") == render()


def test_the_module_entry_writes_the_page_under_its_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`python -m ethos.surface.cli.reference <root>` writes the page under the root it is given."""
    (tmp_path / PAGE).parent.mkdir(parents=True)
    monkeypatch.setattr(sys, "argv", ["ethos", str(tmp_path)])
    runpy.run_module("ethos.surface.cli.reference", run_name="__main__")
    assert (tmp_path / PAGE).is_file()
