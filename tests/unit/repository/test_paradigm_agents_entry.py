"""The declared agent entry opening, judged over a tracked entry."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import paradigm_report

if TYPE_CHECKING:
    from pathlib import Path

_AGENTS = "AGENTS.md"
_ENTRY = load_repository_paradigm().root.agents_entry


def test_an_entry_opening_without_the_declared_paragraph_reports_the_gap(
    tmp_path: Path,
) -> None:
    """An entry that opens with anything else leaves the operating contract unstated."""
    report = paradigm_report(tmp_path, {**CONFORMING, _AGENTS: "# Agents\n\nLocal rules only.\n"})
    assert report["verdict"] == "pass"
    assert report["required_gaps"] == []
    assert "repository_paradigm_agents_entry:AGENTS.md" in report["reported_gaps"]
    gap = next(item for item in report["gaps"] if item["obligation"] == "agents-entry")
    assert _ENTRY in gap["repair"]


def test_an_entry_opening_keeps_its_local_sections_after_the_paragraph(tmp_path: Path) -> None:
    """The declared paragraph opens the entry; what follows stays the repository's own."""
    entry = f"# Agent Entry\n\n{_ENTRY}\n\n## Local\n\nOwn rules.\n"
    report = paradigm_report(tmp_path, {**CONFORMING, _AGENTS: entry})
    assert "repository_paradigm_agents_entry:AGENTS.md" not in report["reported_gaps"]


def test_a_paragraph_after_the_first_local_section_reports_the_gap(tmp_path: Path) -> None:
    """A contract reached only after local material is not the entry's opening."""
    entry = f"# Agent Entry\n\n## Local\n\n{_ENTRY}\n"
    report = paradigm_report(tmp_path, {**CONFORMING, _AGENTS: entry})
    assert "repository_paradigm_agents_entry:AGENTS.md" in report["reported_gaps"]
