"""The declared agent entry opening, judged over a tracked entry."""

from __future__ import annotations

import textwrap
from pathlib import Path

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.gap import document_opening
from ethos.repository.paradigm.gap import words
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import paradigm_report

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


def test_an_entry_wrapping_the_paragraph_across_lines_conforms(tmp_path: Path) -> None:
    """The check compares words, so a paragraph laid out in several lines still opens the entry."""
    entry = f"# Agent Entry\n\n{textwrap.fill(_ENTRY, 60)}\n\n## Local\n\nOwn rules.\n"
    report = paradigm_report(tmp_path, {**CONFORMING, _AGENTS: entry})
    assert "repository_paradigm_agents_entry:AGENTS.md" not in report["reported_gaps"]


def test_local_text_above_the_paragraph_in_a_headingless_entry_reports_the_gap(
    tmp_path: Path,
) -> None:
    """With no heading to bound the opening, its first paragraph is the whole opening."""
    entry = f"Local rules only.\n\n{_ENTRY}\n"
    report = paradigm_report(tmp_path, {**CONFORMING, _AGENTS: entry})
    assert "repository_paradigm_agents_entry:AGENTS.md" in report["reported_gaps"]


def test_a_headingless_entry_opens_before_its_first_list_not_at_its_first_paragraph(
    tmp_path: Path,
) -> None:
    """A list before the paragraph is local material; the opening ends where that block starts."""
    entry = f"- run the checks\n- then commit\n\n{_ENTRY}\n"
    report = paradigm_report(tmp_path, {**CONFORMING, _AGENTS: entry})
    assert "repository_paradigm_agents_entry:AGENTS.md" in report["reported_gaps"]


def test_an_empty_entry_reports_the_gap(tmp_path: Path) -> None:
    """An empty opening carries nothing, which is missing rather than blank-and-compliant."""
    report = paradigm_report(tmp_path, {**CONFORMING, _AGENTS: ""})
    assert "repository_paradigm_agents_entry:AGENTS.md" in report["reported_gaps"]


def test_a_crlf_entry_opens_with_the_paragraph(tmp_path: Path) -> None:
    """A checkout with CRLF line endings leaves the opening's words unchanged."""
    entry = f"# Agent Entry\r\n\r\n{_ENTRY}\r\n\r\n## Local\r\n\r\nOwn rules.\r\n"
    assert words(document_opening(entry)) == words(_ENTRY)
    report = paradigm_report(tmp_path, {**CONFORMING, _AGENTS: entry})
    assert "repository_paradigm_agents_entry:AGENTS.md" not in report["reported_gaps"]


def test_a_byte_order_mark_leaves_the_paragraph_as_the_opening(tmp_path: Path) -> None:
    """A byte-order mark is not text that precedes the title."""
    entry = f"﻿# Agent Entry\n\n{_ENTRY}\n"
    report = paradigm_report(tmp_path, {**CONFORMING, _AGENTS: entry})
    assert "repository_paradigm_agents_entry:AGENTS.md" not in report["reported_gaps"]


def test_ethos_own_entry_opens_with_the_declared_paragraph() -> None:
    """The repository that declares the paradigm is read by it like any governed repository."""
    root = Path(__file__).resolve().parents[3]
    text = (root / _AGENTS).read_text(encoding="utf-8-sig")
    assert words(_ENTRY) in words(document_opening(text))
