"""The reference page renders in this process, and its writer puts it under a root."""

from __future__ import annotations

import runpy
import subprocess
import sys
from typing import TYPE_CHECKING

from ethos.surface.cli.reference import PAGE
from ethos.surface.cli.reference import WRITER
from ethos.surface.cli.reference import main
from ethos.surface.cli.reference import render

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_render_keeps_the_page_shape_and_names_its_writer() -> None:
    """The page opens with its front matter and title, names the writer, then renders the tree."""
    page = render()
    assert page.startswith("---\nsubject: ethos:commands\n")
    assert "role: reference\n" in page
    lines = page.splitlines()
    headings = [index for index, line in enumerate(lines) if line.startswith("## ")]
    assert headings, "the page carries no rendered command section"
    assert lines[headings[0] - 1] == ""
    for name in ("lane", "hook", "release"):
        assert any(f"ethos {name}" in line for line in lines)
    assert WRITER in page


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
    monkeypatch.delitem(sys.modules, "ethos.surface.cli.reference")
    runpy.run_module("ethos.surface.cli.reference", run_name="__main__")
    assert (tmp_path / PAGE).is_file()


def test_the_written_head_wraps_at_the_repository_width() -> None:
    """The hand-written prose keeps the configured 100-column wrap beside the rendered body."""
    head = render().split("\n## ", 1)[0]
    assert max(len(line) for line in head.splitlines()) <= 100


def test_the_module_entry_with_no_argument_writes_at_the_worktree_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A writer run from a subdirectory writes the page at the worktree root, not beneath it."""
    root = tmp_path / "repo"
    (root / PAGE).parent.mkdir(parents=True)
    (root / "docs" / "nested").mkdir()
    subprocess.run(["git", "init", "--quiet", str(root)], check=True)
    monkeypatch.chdir(root / "docs" / "nested")
    monkeypatch.setattr(sys, "argv", ["ethos"])
    monkeypatch.delitem(sys.modules, "ethos.surface.cli.reference")
    runpy.run_module("ethos.surface.cli.reference", run_name="__main__")
    assert (root / PAGE).is_file()
    assert not (root / "docs" / "nested" / PAGE).exists()
