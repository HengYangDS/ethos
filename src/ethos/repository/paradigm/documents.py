"""Document conventions of the repository paradigm.

Documents under the profile docs root begin with plain YAML front matter, and a
repository that keeps decision records names each with the shared grammar.
"""

import posixpath
import re
from typing import TYPE_CHECKING

from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import document_opening
from ethos.repository.paradigm.gap import tracked_text
from ethos.repository.paradigm.gap import words
from ethos.repository.profile import RepositoryRoots
from ethos.repository.profile import load_repository_profile
from ethos.repository.registry.docs.registry import front_matter

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import RepositoryParadigm

_RECORD = re.compile(r"(?i)a?dr[-_ ]?(\d+)[-_ ]*(.*)\.md")
_WORD = re.compile(r"[a-z0-9]+")


def document_gaps(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Report document-shape deviations over the tracked tree.

    Documents without leading front matter and nonstandard decision record names are gaps, and so
    is an agent entry whose opening lacks the paragraph the paradigm declares.
    """
    profile = load_repository_profile(root)
    roots = profile.declaration.roots if profile.declaration else RepositoryRoots()
    prefix = f"{roots.docs.rstrip('/')}/"
    for path in sorted(entry for entry in tracked if entry.startswith(prefix)):
        if not path.endswith(".md"):
            continue
        opening = (tracked_text(root, path, tracked) or "").splitlines()[:2]
        if opening[:1] == ["---"]:
            yield from _departure_gaps(paradigm, root, path)
            continue
        repair = (
            f"remove the <!-- and --> lines so YAML front matter starts {path}"
            if opening == ["<!--", "---"]
            else f"begin {path} with YAML front matter carrying subject, role, state and relations"
        )
        yield ParadigmGap("front-matter", path, repair)
    yield from _decision_record_gaps(paradigm, tracked)
    yield from _agents_entry_gaps(paradigm, root, tracked)


def _departure_gaps(paradigm: RepositoryParadigm, root: Path, path: str) -> Iterator[ParadigmGap]:
    """Report a page's departing state or the retired relation, leaving malformed metadata alone."""
    try:
        metadata = front_matter(root / path)
    except ValueError:
        return
    state = metadata.get("state")
    target = paradigm.documents.departing_target(state) if isinstance(state, str) else None
    if target is not None:
        yield ParadigmGap("document-state-departed", path, f"write {path}'s state as {target}")
    relations = metadata.get("relations")
    if isinstance(relations, dict) and "canonical_for" in relations:
        yield ParadigmGap(
            "document-relation-departed",
            path,
            f"remove canonical_for from {path}'s relations; the design contract's links own"
            " which page is normative",
        )


def _agents_entry_gaps(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Report an entry whose opening omits the declared paragraph.

    The entry's name and paragraph come from the paradigm, and its opening is what follows a
    leading title up to the first section, so the heading and sections stay the repository's own.
    """
    entry = paradigm.root.agent_entry_document
    text = tracked_text(root, entry, tracked)
    if text is None:
        return
    wanted = words(paradigm.root.agents_entry)
    if wanted and wanted in words(document_opening(text)):
        return
    yield ParadigmGap(
        "agents-entry",
        entry,
        f"open {entry} with: {paradigm.root.agents_entry}",
    )


def is_decision_record(basename: str) -> bool:
    """Return whether a basename names a numbered decision record, which its grammar judges."""
    return _RECORD.fullmatch(basename) is not None


def _decision_record_gaps(
    paradigm: RepositoryParadigm, tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Name every numbered decision record dr-NNNN-<topic>.md, wherever it is kept."""
    grammar = re.compile(paradigm.documents.decision_record_name)
    for path in sorted(tracked):
        directory, basename = posixpath.split(path)
        record = _RECORD.fullmatch(basename)
        if record is None or grammar.fullmatch(basename):
            continue
        if not path.startswith(paradigm.immutable_roots):
            topic = "-".join(_WORD.findall(record.group(2).lower())) or "<topic>"
            name = posixpath.join(directory, f"dr-{int(record.group(1)):04d}-{topic}.md")
            yield ParadigmGap("decision-record", path, f"rename {path} to {name}")
