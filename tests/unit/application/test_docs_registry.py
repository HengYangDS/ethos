"""The docs-registry provider reads the marks only at the repository top, like the status report."""

from __future__ import annotations

from typing import TYPE_CHECKING

import ethos.application.docs_registry as docs_registry
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.registry.docs.registry import front_matter
from tests.support.documentation import decision_fixture
from tests.support.documentation import documentation_fixture
from tests.support.documentation import mark_generated
from tests.support.documentation import over_ceiling_page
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
    """A nested root applies no top-level mark: the tracked page is bounded, the untracked unread.

    The top-level rule is spelled like the caller's own path, so a read from below would apply it
    to this page; the page is over the ceiling, so a wrongly applied mark would drop its gap. The
    untracked page is the control for the page set: a report sent to the pages on disk would
    bound it too.
    """
    repo = init_git_repo(tmp_path / "repo")
    nested = repo / "docs"
    over_ceiling_page(nested, _PAGE)
    mark_generated(repo, _PAGE)
    commit_fixture(repo, "a nested page and a top-level mark")
    untracked = "docs/reference/untracked.md"
    over_ceiling_page(nested, untracked)

    gaps = docs_registry.docs_registry_report(nested)["required_gaps"]
    assert isinstance(gaps, list)

    assert any(gap.startswith(f"docs_length_exceeded:{_PAGE}:") for gap in gaps)
    assert not any(gap.startswith(f"docs_length_exceeded:{untracked}:") for gap in gaps)


def test_docs_registry_lifts_the_ceiling_only_where_the_top_level_mark_is_read(
    tmp_path: Path,
) -> None:
    """The same page and mark judged at the top: unmarked it is bounded, marked only it is not.

    The nested test above leans on this one. At the top the committed mark reaches the report,
    so the nested page's gap shows the gate below the repository top, not a mark that never
    works anywhere; and both answers are the report's own, with no collaborator replaced. The
    marked list loses exactly the length gap and gains none, so the mark removes the ceiling and
    leaves every other check in place.
    """
    repo = init_git_repo(tmp_path / "repo")
    over_ceiling_page(repo, _PAGE)
    commit_fixture(repo, "an over-ceiling page with no mark")

    unmarked = docs_registry.docs_registry_report(repo)["required_gaps"]
    assert isinstance(unmarked, list)
    length_gap = next(gap for gap in unmarked if gap.startswith(f"docs_length_exceeded:{_PAGE}:"))

    mark_generated(repo, _PAGE)
    commit_fixture(repo, "a committed top-level mark receiving the page")

    marked = docs_registry.docs_registry_report(repo)["required_gaps"]
    assert isinstance(marked, list)
    assert {gap for gap in unmarked if gap not in marked} == {length_gap}
    assert {gap for gap in marked if gap not in unmarked} == set()


def test_a_refused_bound_read_sends_the_report_to_the_pages_on_disk(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Git refusing the page list is "no tracked list": an untracked page is judged again.

    `bound_documents` answers `None` for a refused listing, and the report reads the pages on
    disk, as it does outside a worktree. A refusal that read as an empty set would judge no page
    and pass.
    """
    repo = init_git_repo(tmp_path / "repo")
    over_ceiling_page(repo, _PAGE)
    monkeypatch.setattr(docs_registry, "bound_documents", lambda _root: (None, frozenset()))

    gaps = docs_registry.docs_registry_report(repo)["required_gaps"]
    assert isinstance(gaps, list)
    assert any(gap.startswith(f"docs_length_exceeded:{_PAGE}:") for gap in gaps)


def test_an_uncommitted_worktree_mark_lifts_the_ceiling(tmp_path: Path) -> None:
    """The bound read is the worktree post-image, so a mark applies before it is committed.

    The page is committed unmarked and bounded first, so the lifted gap below is the mark's doing;
    `.git/info/attributes` is out of that read, which the docs-health case pins.
    """
    repo = init_git_repo(tmp_path / "repo")
    over_ceiling_page(repo, _PAGE)
    commit_fixture(repo, "an over-ceiling page")

    assert docs_registry.docs_registry_report(repo)["required_gaps"] == [
        f"docs_length_exceeded:{_PAGE}:{_CEILING + 1}>{_CEILING}"
    ]

    mark_generated(repo, _PAGE)

    assert docs_registry.docs_registry_report(repo)["required_gaps"] == []


def test_docs_registry_reads_a_byte_order_mark_before_the_front_matter(tmp_path: Path) -> None:
    """An editor's byte order mark is invisible to the reader, not a page without metadata."""
    path = tmp_path / _PAGE
    path.parent.mkdir(parents=True)
    page = documentation_fixture("demo:page", "reference", "canonical", "Page")
    path.write_bytes(b"\xef\xbb\xbf" + page.encode())

    report = docs_registry.docs_registry_report(tmp_path)

    assert report["missing_metadata"] == []
    assert front_matter(path)["subject"] == "demo:page"


def test_a_byte_order_mark_on_a_decision_record_keeps_its_sections(tmp_path: Path) -> None:
    """The decision validator drops the mark too, so the record keeps the metadata and body."""
    repo = init_git_repo(tmp_path / "repo")
    decisions = repo / "docs/decisions"
    decisions.mkdir(parents=True)
    record = decisions / "dr-0001-shared-rationale.md"
    record.write_bytes(b"\xef\xbb\xbf" + decision_fixture().encode())
    entrance = documentation_fixture("sample:decisions", "index", "canonical", "Decisions")
    (decisions / "README.md").write_text(entrance + "\n- [DR-0001](dr-0001-shared-rationale.md)\n")
    commit_fixture(repo, "a decision record with a byte order mark")

    report = docs_registry.docs_registry_report(repo)

    assert report["required_gaps"] == []
    assert report["verdict"] == "pass"


def test_a_byte_order_mark_leaves_no_front_matter_paragraph_for_the_visible_reader(
    tmp_path: Path,
) -> None:
    """The visible-section reader drops the mark, so marked front matter is no body guidance."""
    path = tmp_path / _PAGE
    path.parent.mkdir(parents=True)
    page = (
        "---\nsubject: demo:page\nrole: reference\nstate: canonical\n\nrelations: {}\n"
        "---\n\n# Page\n"
    )
    path.write_bytes(b"\xef\xbb\xbf" + page.encode())

    report = docs_registry.docs_registry_report(tmp_path)

    assert report["missing_visible_sections"] == [f"docs_visible_guidance_missing:{_PAGE}"]
