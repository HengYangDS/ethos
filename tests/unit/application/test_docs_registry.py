"""The docs-registry provider reads the marks only at the repository top, like the status report."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ethos.adapters.repo import git_attributes
from ethos.application import docs_registry
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import init_git_repo

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

_CEILING = load_repository_paradigm().parameter_defaults("size")["document_nonblank_lines"]
_PAGE = "docs/reference/page.md"


def test_docs_registry_report_bounds_a_page_below_the_top_despite_a_top_level_mark(
    tmp_path: Path,
) -> None:
    """A nested root reads no mark at the top: its page is bounded, as the page on disk is read.

    The top-level rule is spelled like the caller's own path, so a read from below would apply it
    to this page; the page is over the ceiling, so a wrongly applied mark would drop its gap.
    """
    repo = init_git_repo(tmp_path / "repo")
    nested = repo / "docs"
    page = nested / _PAGE
    page.parent.mkdir(parents=True)
    front = (
        "---\nsubject: sample:topic\nrole: reference\nstate: canonical\nrelations: {}\n---\n\n"
        "# Topic\n\nPurpose: exercise length.\n"
    )
    page.write_text(front + "record\n\n" * _CEILING, encoding="utf-8")
    written = page.read_text(encoding="utf-8")
    assert sum(bool(line.strip()) for line in written.splitlines()) > _CEILING
    attributes = repo / ".gitattributes"
    attributes.write_text(
        attributes.read_text(encoding="utf-8") + f"{_PAGE} linguist-generated\n", encoding="utf-8"
    )
    commit_fixture(repo, "a nested page and a top-level mark")

    gaps = docs_registry.docs_registry_report(nested)["required_gaps"]
    assert isinstance(gaps, list)

    assert any(gap.startswith(f"docs_length_exceeded:{_PAGE}:") for gap in gaps)


def test_docs_registry_asks_for_no_tracked_list_or_marks_below_the_top(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The seam gets neither a tracked list nor marks below the top, so no name can be marked.

    The patched reader answers with a mark wherever it is called, so the empty set the seam
    receives proves the top gate kept the read from happening; a reader answering the empty set
    would give the same seam value with or without the gate, and the assertion could not fail.
    """
    repo = init_git_repo(tmp_path / "repo")
    nested = repo / "docs"
    nested.mkdir()
    captured: dict[str, object] = {}

    def health(_root: Path, **kwargs: object) -> dict[str, object]:
        captured.update(kwargs)
        return {"verdict": "pass", "required_gaps": []}

    def marks(_root: object, _paths: object) -> frozenset[str]:
        return frozenset({"docs/page.md"})

    monkeypatch.setattr(docs_registry, "docs_health_report", health)
    monkeypatch.setattr(git_attributes, "worktree_received_paths", marks)
    assert docs_registry.docs_registry_report(nested) == {"verdict": "pass", "required_gaps": []}
    assert captured["tracked_documents"] is None
    assert captured["received_paths"] == frozenset()
