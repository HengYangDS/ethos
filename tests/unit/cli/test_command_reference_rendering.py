"""The reference page renders in this process, and its writer puts it under a root."""

from __future__ import annotations

import runpy
import sys
import tomllib
from pathlib import Path

import pytest

from ethos.application.console import resolved_root_bound
from ethos.surface.cli.reference import PAGE
from ethos.surface.cli.reference import WRITER
from ethos.surface.cli.reference import main
from ethos.surface.cli.reference import render
from tests.support.governed_repository import init_git_repo

ROOT = Path(__file__).resolve().parents[3]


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


@pytest.mark.parametrize("built", [False, True], ids=["plain-directory", "worktree-top"])
def test_the_module_entry_writes_the_page_under_its_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, built: bool
) -> None:
    """An explicit root is kept as given outside a worktree and is its own top inside one."""
    root = init_git_repo(tmp_path / "repo") if built else tmp_path / "plain"
    root.mkdir(exist_ok=True)
    (root / PAGE).parent.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(sys, "argv", ["ethos", str(root)])
    monkeypatch.delitem(sys.modules, "ethos.surface.cli.reference")
    # The entry resolves a root for the console's later readers; the scope keeps a temporary
    # root from outliving the run.
    with resolved_root_bound(None):
        runpy.run_module("ethos.surface.cli.reference", run_name="__main__")
    assert (root / PAGE).is_file()


def _repository_width() -> int:
    """Return the prose width the repository's own Markdown formatter configures."""
    config = tomllib.loads(
        (ROOT / ".config/checks/prettier/prettier.toml").read_text(encoding="utf-8")
    )
    return int(config["printWidth"])


def test_the_written_head_wraps_at_the_repository_width() -> None:
    """The hand-written prose keeps the configured wrap beside the rendered body."""
    head = render().split("\n## ", 1)[0]
    lines = head.splitlines()
    assert max(len(line) for line in lines) <= _repository_width()
    purpose = next(index for index, line in enumerate(lines) if line.startswith("Purpose:"))
    sentence = []
    for line in lines[purpose:]:
        sentence.append(line)
        if line.rstrip().endswith("."):
            break
    else:
        pytest.fail("the purpose sentence carries no line that ends it")
    assert len(sentence) > 1, "the purpose sentence does not wrap"


def test_the_module_entry_with_no_argument_writes_at_the_worktree_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A writer run from a subdirectory writes the page at the worktree root, not beneath it."""
    root = init_git_repo(tmp_path / "repo")
    (root / PAGE).parent.mkdir(parents=True)
    (root / "docs" / "nested").mkdir()
    monkeypatch.chdir(root / "docs" / "nested")
    monkeypatch.setattr(sys, "argv", ["ethos"])
    monkeypatch.delitem(sys.modules, "ethos.surface.cli.reference")
    with resolved_root_bound(None):
        runpy.run_module("ethos.surface.cli.reference", run_name="__main__")
    assert (root / PAGE).is_file()
    assert not (root / "docs" / "nested" / PAGE).exists()
