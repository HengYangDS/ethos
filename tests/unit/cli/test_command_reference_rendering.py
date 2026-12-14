"""The reference page renders in this process, and its writer puts it under a root."""

from __future__ import annotations

import runpy
import sys
import tomllib
from pathlib import Path

import pytest

from ethos.application.console import resolved_root_bound
from ethos.contracts.outcome import OutcomeError
from ethos.surface.cli.reference import PAGE
from ethos.surface.cli.reference import WRITER
from ethos.surface.cli.reference import _write_page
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


@pytest.mark.parametrize("existing", [False, True], ids=["fresh-root", "page-present"])
def test_the_writer_puts_the_page_under_the_given_root(tmp_path: Path, *, existing: bool) -> None:
    """The writer creates or reuses the page's directory and replaces a stale page with the render.

    The `newline` argument is what keeps the file LF, and no host this suite runs on has another
    native ending, so the byte comparison cannot tell the two apart there.
    """
    if existing:
        (tmp_path / PAGE).parent.mkdir(parents=True)
        (tmp_path / PAGE).write_text("stale\r\n", encoding="utf-8", newline="")
    _write_page(tmp_path)
    assert (tmp_path / PAGE).read_bytes() == render().encode()


def test_the_module_entry_refuses_a_root_the_filesystem_does_not_have(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A mistyped root on the command line fails before the writer runs, and gains no page."""
    missing = tmp_path / "no-such-root"
    monkeypatch.setattr(sys, "argv", ["ethos", str(missing)])
    monkeypatch.delitem(sys.modules, "ethos.surface.cli.reference")
    with resolved_root_bound(None), pytest.raises(OutcomeError) as refused:
        runpy.run_module("ethos.surface.cli.reference", run_name="__main__")
    # The refusal names its cause: the probe's git spawn has no working directory to start in.
    assert "git_process_spawn_failed" in str(refused.value)
    assert not missing.exists()


@pytest.mark.parametrize("built", [False, True], ids=["plain-directory", "worktree-top"])
def test_the_module_entry_writes_the_page_under_its_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, built: bool
) -> None:
    """An explicit root is kept as given outside a worktree and is its own top inside one."""
    root = init_git_repo(tmp_path / "repo") if built else tmp_path / "plain"
    root.mkdir(exist_ok=True)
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
        if not line.strip():
            break
        sentence.append(line)
        if line.rstrip().endswith("."):
            break
    else:
        pytest.fail("the purpose paragraph ends without a sentence stop")
    assert sentence[-1].rstrip().endswith("."), "the purpose sentence carries no line that ends it"
    assert len(sentence) > 1, "the purpose sentence does not wrap"


def test_the_module_entry_with_no_argument_writes_at_the_worktree_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A writer run from a subdirectory writes the page at the worktree root, not beneath it."""
    root = init_git_repo(tmp_path / "repo")
    (root / "docs" / "nested").mkdir(parents=True)
    monkeypatch.chdir(root / "docs" / "nested")
    monkeypatch.setattr(sys, "argv", ["ethos"])
    monkeypatch.delitem(sys.modules, "ethos.surface.cli.reference")
    with resolved_root_bound(None):
        runpy.run_module("ethos.surface.cli.reference", run_name="__main__")
    assert (root / PAGE).is_file()
    assert not (root / "docs" / "nested" / PAGE).exists()
