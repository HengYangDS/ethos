"""Canonical documentation carriers shared by reader-quality regressions."""


def documentation_fixture(subject: str, role: str, state: str, title: str) -> str:
    """Build one canonical documentation carrier for health and navigation cases."""
    return (
        f"---\nsubject: {subject}\nrole: {role}\nstate: {state}\nrelations: {{}}\n---\n\n"
        f"# {title}\n\nStatus: {state}.\n\nPurpose: exercise docs health.\n\nSee also: none.\n"
    )


def nonblank_lines(text: str) -> int:
    """Count the nonblank lines of a carrier, the measure the length ceiling reads."""
    return sum(bool(line.strip()) for line in text.splitlines())


def padded_to(text: str, nonblank: int) -> str:
    """Pad a carrier with numbered lines until it holds exactly `nonblank` nonblank lines.

    The length cases build a page to a count and derive the expected
    `docs_length_exceeded:<path>:<count>><ceiling>` gap from the same count, so the page and the
    gap cannot drift apart. A carrier already longer than the count cannot be padded down to it,
    so that request is refused rather than answered with a page of another length.
    """
    held = nonblank_lines(text)
    if held > nonblank:
        message = f"the carrier holds {held} nonblank lines, more than the {nonblank} requested"
        raise ValueError(message)
    return text + "".join(f"\nLine {number}.\n" for number in range(nonblank - held))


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
