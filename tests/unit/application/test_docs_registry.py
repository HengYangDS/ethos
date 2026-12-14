"""The docs-registry provider reads the marks only at the repository top, like the status report."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ethos.application import docs_registry
from tests.support.governed_repository import init_git_repo

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_docs_registry_report_reads_no_tracked_list_below_the_repository_top(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A nested root hands the registry no tracked list and no marks; its pages come from disk."""
    repo = init_git_repo(tmp_path / "repo")
    nested = repo / "docs"
    nested.mkdir()
    captured: dict[str, object] = {}

    def health(_root: Path, **kwargs: object) -> dict[str, object]:
        captured.update(kwargs)
        return {}

    monkeypatch.setattr(docs_registry, "docs_health_report", health)

    assert docs_registry.docs_registry_report(nested) == {}
    assert captured["tracked_documents"] is None
    assert captured["received_paths"] == frozenset()
