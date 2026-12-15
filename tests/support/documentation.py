"""Canonical documentation carriers shared by reader-quality regressions."""

from typing import TYPE_CHECKING

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from tests.support.governed_repository import write_file

if TYPE_CHECKING:
    from pathlib import Path


def documentation_fixture(subject: str, role: str, state: str, title: str) -> str:
    """Build one canonical documentation carrier for health and navigation cases."""
    return (
        f"---\nsubject: {subject}\nrole: {role}\nstate: {state}\nrelations: {{}}\n---\n\n"
        f"# {title}\n\nStatus: {state}.\n\nPurpose: exercise docs health.\n\nSee also: none.\n"
    )


def padded_to(text: str, nonblank: int) -> str:
    """Pad a carrier with numbered lines until it holds exactly `nonblank` nonblank lines.

    The length cases build a page to a count and derive the expected
    `docs_length_exceeded:<path>:<count>><ceiling>` gap from the same count, so the page and the
    gap cannot drift apart. A carrier already longer than the count cannot be padded down to it,
    so that request is refused rather than answered with a page of another length.
    """
    held = sum(bool(line.strip()) for line in text.splitlines())
    if held > nonblank:
        message = f"the carrier holds {held} nonblank lines, more than the {nonblank} requested"
        raise ValueError(message)
    return text + "".join(f"\nLine {number}.\n" for number in range(nonblank - held))


def over_ceiling_page(
    root: Path, relative: str, *, subject: str = "sample:page", title: str = "Page"
) -> None:
    """Write one canonical reference page over the paradigm's ceiling; the caller commits it."""
    ceiling = load_repository_paradigm().parameter_defaults("size")["document_nonblank_lines"]
    text = documentation_fixture(subject, "reference", "canonical", title)
    write_file(root / relative, padded_to(text, ceiling + 1))


def mark_generated(root: Path, relative: str) -> None:
    """Append one generated mark for `relative` to the worktree's top-level `.gitattributes`."""
    attributes = root / ".gitattributes"
    held = attributes.read_text(encoding="utf-8")
    separator = "" if not held or held.endswith("\n") else "\n"
    write_file(attributes, f"{held}{separator}{relative} linguist-generated\n")


def decision_fixture(identity: str = "DR-0001", *, subject: str = "sample:decision") -> str:
    """Build a complete accepted decision for shared identity and rationale checks."""
    return (
        f"---\nsubject: {subject}\nrole: decision\nstate: canonical\n"
        f"decision_id: {identity}\ndecision_status: accepted\nrelations: {{}}\n---\n\n"
        f"# {identity}: Shared rationale\n\n"
        "## Context\n\nA lasting choice needs an explicit reason.\n\n"
        "## Decision\n\nKeep rationale with its semantic owner.\n\n"
        "## Alternatives Rejected\n\nAn execution log cannot explain the trade-off.\n\n"
        "## Consequences and Boundary\n\nCurrent behavior stays with the contract.\n\n"
        "## Evidence and Revisit\n\nRevisit when the original assumptions change.\n"
    )
