"""The reference page renders in this process, and its writer puts it under a root."""

from __future__ import annotations

import runpy
import sys
import types
from importlib.machinery import ModuleSpec
from pathlib import Path

import pytest

from ethos.application.console import resolved_root_bound
from ethos.contracts.operations.catalog import GROUPS
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.surface.cli.reference import PAGE
from ethos.surface.cli.reference import WRITER
from ethos.surface.cli.reference import render
from tests.support.governed_repository import init_git_repo


def test_render_keeps_the_page_shape_and_names_its_writer() -> None:
    """The page opens with its front matter and title, names the writer, then renders the tree."""
    page = render()
    assert page.startswith("---\nsubject: ethos:commands\n")
    assert "role: reference\n" in page
    lines = page.splitlines()
    headings = [index for index, line in enumerate(lines) if line.startswith("## ")]
    assert headings, "the page carries no rendered command section"
    assert lines[headings[0] - 1] == ""
    hidden = sorted(name for name, group in GROUPS.items() if group.hidden)
    assert hidden, "the catalogue declares no hidden group, so include_hidden would go untested"
    for name in hidden:
        assert any(f"ethos {name}" in line for line in lines)
    assert WRITER in page


def test_the_module_entry_refuses_a_root_the_filesystem_does_not_have(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A mistyped root on the command line fails before the writer runs, and gains no page.

    The entry reports the refusal as one line on stderr and exits 1, as the product's other
    module entries do, rather than letting a traceback stand for it.
    """
    missing = tmp_path / "no-such-root"
    monkeypatch.setattr(sys, "argv", ["ethos", str(missing)])
    monkeypatch.delitem(sys.modules, "ethos.surface.cli.reference")
    with resolved_root_bound(), pytest.raises(SystemExit) as refused:
        runpy.run_module("ethos.surface.cli.reference", run_name="__main__", alter_sys=True)
    assert refused.value.code == 1
    # The refusal names its cause: the probe's git spawn has no working directory to start in.
    assert capsys.readouterr().err == f"{WRITER}: refused: git_process_spawn_failed\n"
    assert not missing.exists()


def test_render_does_not_depend_on_the_module_invocation(monkeypatch: pytest.MonkeyPatch) -> None:
    """Started as `python -m`, Cyclopts writes `-m <module>` into usage lines; the page does not.

    Measured 2026-12-15: with `__main__.__spec__` naming this module and `sys.argv[0]` its
    origin — what the documented writer sets — every usage line carried the module invocation,
    so the written page differed from the same render in-process.
    """
    plain = render()
    origin = str(Path(__file__).resolve().parents[3] / "src/ethos/surface/cli/reference.py")
    fake = types.ModuleType("__main__")
    spec = ModuleSpec("ethos.surface.cli.reference", None, origin=origin)
    fake.__spec__ = spec
    monkeypatch.setitem(sys.modules, "__main__", fake)
    monkeypatch.setattr(sys, "argv", [origin])

    assert render() == plain
    # The restore is what keeps in-process callers from inheriting a cleared spec, and nothing else
    # reads it here: without this line, deleting the `finally` assignment leaves the suite green.
    assert fake.__spec__ is spec


@pytest.mark.parametrize("built", [False, True], ids=["plain-directory", "worktree-top"])
@pytest.mark.parametrize("existing", [False, True], ids=["fresh-page", "stale-page"])
def test_the_module_entry_writes_the_page_under_its_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, built: bool, existing: bool
) -> None:
    r"""An explicit root is kept as given outside a worktree and is its own top inside one.

    The entry creates the page's directory when it is absent and replaces a stale page with the
    render. The page carries no carriage return, which is where `newline="\\n"` is observable: a
    host whose native ending is CRLF would otherwise translate every line, while on a POSIX host
    the two forms write the same bytes and the equality below cannot tell them apart.
    """
    root = init_git_repo(tmp_path / "repo") if built else tmp_path / "plain"
    root.mkdir(exist_ok=True)
    if existing:
        (root / PAGE).parent.mkdir(parents=True, exist_ok=True)
        (root / PAGE).write_text("stale\r\n", encoding="utf-8", newline="")
    monkeypatch.setattr(sys, "argv", ["ethos", str(root)])
    monkeypatch.delitem(sys.modules, "ethos.surface.cli.reference")
    # The entry resolves a root for the console's later readers; the scope keeps a temporary
    # root from outliving the run.
    with resolved_root_bound():
        runpy.run_module("ethos.surface.cli.reference", run_name="__main__", alter_sys=True)
    written = (root / PAGE).read_bytes()
    assert b"\r" not in written
    assert written == render().encode()


def _repository_width() -> int:
    """Return the column width the paradigm's Markdown formatter binding declares.

    The binding preserves prose as written (`proseWrap = "preserve"`), so `printWidth` is a
    convention this test enforces on the hand-written head, not something the formatter applies
    to the page. The value is read from its one owner, the paradigm declaration.
    """
    binding = next(item for item in load_repository_paradigm().formatter if ".md" in item.suffixes)
    return int(binding.settings["printWidth"])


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
    with resolved_root_bound():
        runpy.run_module("ethos.surface.cli.reference", run_name="__main__", alter_sys=True)
    assert (root / PAGE).is_file()
    assert not (root / "docs" / "nested" / PAGE).exists()
