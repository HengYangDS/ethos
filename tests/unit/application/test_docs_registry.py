"""The docs-registry provider reads the marks only at the repository top, like the status report."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ethos.application import docs_registry
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import init_git_repo

if TYPE_CHECKING:
    from pathlib import Path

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


def test_docs_registry_lifts_the_ceiling_only_where_the_top_level_mark_is_read(
    tmp_path: Path,
) -> None:
    """The same page and mark judged at the top: unmarked it is bounded, marked it is not.

    The nested test above leans on this one. At the top the committed mark reaches the report,
    so the nested page's gap shows the gate below the repository top, not a mark that never
    works anywhere; and both answers are the report's own, with no collaborator replaced.
    """
    repo = init_git_repo(tmp_path / "repo")
    page = repo / _PAGE
    page.parent.mkdir(parents=True)
    front = (
        "---\nsubject: sample:topic\nrole: reference\nstate: canonical\nrelations: {}\n---\n\n"
        "# Topic\n\nPurpose: exercise length.\n"
    )
    page.write_text(front + "record\n\n" * _CEILING, encoding="utf-8")
    commit_fixture(repo, "an over-ceiling page with no mark")

    unmarked = docs_registry.docs_registry_report(repo)["required_gaps"]
    assert isinstance(unmarked, list)
    assert any(gap.startswith(f"docs_length_exceeded:{_PAGE}:") for gap in unmarked)

    attributes = repo / ".gitattributes"
    attributes.write_text(
        attributes.read_text(encoding="utf-8") + f"{_PAGE} linguist-generated\n", encoding="utf-8"
    )
    commit_fixture(repo, "a committed top-level mark receiving the page")

    marked = docs_registry.docs_registry_report(repo)["required_gaps"]
    assert isinstance(marked, list)
    assert not any(gap.startswith(f"docs_length_exceeded:{_PAGE}:") for gap in marked)
