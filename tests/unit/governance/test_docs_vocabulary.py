"""The docs readers take the metadata fields, states and roles from the paradigm's declaration."""

from typing import TYPE_CHECKING

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.design.integrity import front_matter_ok
from ethos.repository.registry.docs.health import docs_health_report
from ethos.repository.registry.docs.health import visible_section_gaps_for_registry
from ethos.repository.registry.docs.registry import allowed_roles
from ethos.repository.registry.docs.registry import allowed_states
from ethos.repository.registry.docs.registry import build_docs_registry
from tests.support.documentation import documentation_fixture
from tests.support.governed_repository import write_file

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

_READERS = (
    "ethos.repository.registry.docs.registry",
    "ethos.repository.registry.docs.health",
    "ethos.repository.design.integrity",
)
_PAGE = "docs/reference/first.md"


def _declare(monkeypatch: pytest.MonkeyPatch, **documents: object) -> None:
    """Hand every docs reader a paradigm whose documents table differs from the packaged one."""
    paradigm = load_repository_paradigm()
    swapped = paradigm.model_copy(
        update={"documents": paradigm.documents.model_copy(update=documents)}
    )
    for module in _READERS:
        monkeypatch.setattr(f"{module}.load_repository_paradigm", lambda: swapped)


def test_states_and_roles_follow_the_declaration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A taxonomy replaces the declared states and extends the roles; a reserved state stays out."""
    _declare(
        monkeypatch,
        states=("draft", "final"),
        departing=(),
        roles=("note",),
        reserved_states=("gone",),
    )
    assert allowed_states(tmp_path) == {"draft", "final"}
    assert allowed_roles(tmp_path) == {"note"}

    write_file(
        tmp_path / "docs/_meta/taxonomy.toml",
        '[states]\nallowed = ["final", "gone"]\n\n[roles]\nallowed = ["extra"]\n',
    )
    assert allowed_states(tmp_path) == {"final"}
    assert allowed_roles(tmp_path) == {"note", "extra"}


def test_a_declared_field_is_required_by_docs_health_and_design_integrity(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A field the declaration adds is missing on a page without it and copied from one with it."""
    page = documentation_fixture("ethos:first", "reference", "canonical", "First")
    path = write_file(tmp_path / _PAGE, page)
    assert docs_health_report(tmp_path)["missing_metadata"] == []
    assert front_matter_ok(path)

    fields = (*load_repository_paradigm().documents.metadata_fields, "owner")
    _declare(monkeypatch, metadata_fields=fields)
    assert docs_health_report(tmp_path)["missing_metadata"] == [_PAGE]
    assert not front_matter_ok(path)

    write_file(path, page.replace("relations: {}", "owner: docs\nrelations: {}"))
    assert docs_health_report(tmp_path)["missing_metadata"] == []
    assert front_matter_ok(path)


def test_a_visible_status_is_compared_with_the_declared_states(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A visible status that names another declared state conflicts; an undeclared word does not."""
    page = documentation_fixture("ethos:first", "reference", "canonical", "First")
    page = page.replace("Status: canonical.", "Status: archived since today.")
    write_file(tmp_path / _PAGE, page)
    registry = build_docs_registry(tmp_path)
    conflict = f"docs_visible_state_conflict:{_PAGE}:archived"
    assert conflict in visible_section_gaps_for_registry(tmp_path, registry)

    _declare(monkeypatch, states=("canonical",))
    assert conflict not in visible_section_gaps_for_registry(tmp_path, registry)
