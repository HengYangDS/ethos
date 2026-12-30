"""Document conventions of the repository paradigm.

Documents under the profile docs root begin with plain YAML front matter, and a
repository that keeps decision records names each with the shared grammar.
"""

import itertools
import posixpath
import re
from datetime import date
from datetime import datetime
from typing import TYPE_CHECKING
from typing import Any

from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import code_block_lines
from ethos.repository.paradigm.gap import document_opening
from ethos.repository.paradigm.gap import tracked_text
from ethos.repository.paradigm.gap import words
from ethos.repository.policy.references.markdown import markdown_tokens
from ethos.repository.profile import RepositoryRoots
from ethos.repository.profile import load_repository_profile
from ethos.repository.registry.docs.registry import front_matter_text

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from markdown_it.token import Token

    from ethos.contracts.paradigm.declaration import RepositoryParadigm

_RECORD = re.compile(r"(?i)a?dr[-_ ]?(\d+)[-_ ]*(.*)\.md")
_WORD = re.compile(r"[a-z0-9]+")
# A status or date line: the label at a line's start, after a list marker or emphasis.
_BODY_LABEL = re.compile(
    r"(?im)^[ \t]*(?:[-*+][ \t]+)?(?:\*\*?|__?)?(status|date)(?:\*\*?|__?)?[ \t]*:"
)
_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
_INDEX_ROW = re.compile(r"(?i)\[?dr-(\d{4})(?![0-9])")
# What the docs registry has a removed record's row say until an engine reads the four statuses.
_RETURNS = "returns with the engine that reads its status"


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
    declared = _declared_paths(paradigm)
    for path in sorted(entry for entry in tracked if entry.startswith(prefix)):
        if not path.endswith(".md"):
            continue
        text = tracked_text(root, path, tracked) or ""
        if text.splitlines()[:1] == ["---"]:
            named = is_decision_record(posixpath.basename(path))
            yield from _departure_gaps(paradigm, text, path)
            yield from _metadata_key_gaps(paradigm, text, path, named=named)
            yield from _role_home_gaps(paradigm, text, path, prefix, declared)
            continue
        opening = text.splitlines()[:2]
        repair = (
            f"remove the <!-- and --> lines so YAML front matter starts {path}"
            if opening == ["<!--", "---"]
            else f"begin {path} with YAML front matter carrying subject, role, state and relations"
        )
        yield ParadigmGap("front-matter", path, repair)
    yield from _decision_record_gaps(paradigm, tracked)
    yield from _decision_form_gaps(paradigm, root, tracked, f"{prefix}decisions/")
    yield from _agents_entry_gaps(paradigm, root, tracked)


def _departure_gaps(paradigm: RepositoryParadigm, text: str, path: str) -> Iterator[ParadigmGap]:
    """Report a page's departing state or the retired relation, leaving malformed metadata alone."""
    try:
        metadata = front_matter_text(text, path)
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
    """Return whether a basename matches the record-name pattern the rename obligation reads."""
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


def _metadata_key_gaps(
    paradigm: RepositoryParadigm, text: str, path: str, *, named: bool
) -> Iterator[ParadigmGap]:
    """Report a key outside a decision record's declared fields, or declared keys out of order.

    A page is a record when its role declares it or the record-name pattern matches its file, the
    two things the docs registry and the rename read; either way its decision fields are its own.
    The order is the metadata fields', the record's fields before `relations`, which ends it.
    """
    try:
        metadata = front_matter_text(text, path)
    except ValueError:
        return
    documents = paradigm.documents
    head = [field for field in documents.metadata_fields if field != "relations"]
    record = named or metadata.get("role") == "decision"
    decision = documents.decision_fields if record else ()
    order = [*head, *decision, "relations"]
    fixes: list[str] = []
    if extra := [key for key in metadata if key not in order]:
        fixes.append(
            f"remove {', '.join(extra)} from {path}'s front matter, which holds {', '.join(order)}"
        )
    if [key for key in metadata if key in order] != [key for key in order if key in metadata]:
        fixes.append(f"write {path}'s front matter in the order {', '.join(order)}")
    if fixes:
        yield ParadigmGap("document-metadata-keys", path, "; ".join(fixes))


def _declared_paths(paradigm: RepositoryParadigm) -> frozenset[str]:
    """Return the paths the declaration names: a requirement or a reader fixes each one."""
    documents = paradigm.documents
    return frozenset(
        {
            *documents.required,
            documents.design_owner.path,
            *(page.path for page in documents.reader),
            *documents.design_owner.projections,
        }
    )


def _role_home_gaps(
    paradigm: RepositoryParadigm, text: str, path: str, prefix: str, declared: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Report a page whose first-level docs directory is not the home of its declared role."""
    try:
        metadata = front_matter_text(text, path)
    except ValueError:
        return
    role = metadata.get("role")
    home = paradigm.documents.role_home.get(role) if isinstance(role, str) else None
    if home is None or path in declared:
        return
    first, nested, _ = path.removeprefix(prefix).partition("/")
    if nested and first == home:
        return
    yield ParadigmGap(
        "document-role-home",
        path,
        f"move {path} to {prefix}{home}/, or correct its role: role {role} has the home {home}",
    )


def _decision_form_gaps(
    paradigm: RepositoryParadigm, root: Path, tracked: frozenset[str], directory: str
) -> Iterator[ParadigmGap]:
    """Report how the decisions directory departs from the docs registry's decision-record form."""
    grammar = re.compile(paradigm.documents.decision_record_name)
    readme = f"{directory}README.md"
    forms: list[str] = []
    held: set[int] = set()
    highest = 0
    for path in sorted(entry for entry in tracked if entry.startswith(directory)):
        name = path.removeprefix(directory)
        if path == readme:
            continue
        record = _RECORD.fullmatch(posixpath.basename(name))
        if "/" in name or record is None:
            yield ParadigmGap(
                "decision-record-form", path, _outside_repair(path, directory, record)
            )
        else:
            forms.append(path)
            number = int(record.group(1))
            held.add(number)
            if grammar.fullmatch(name) is not None:
                highest = max(highest, number)
    for path in forms:
        yield from _record_form_gaps(root, path, tracked)
    yield from _index_gaps(root, readme, tracked, held, highest)


def _outside_repair(path: str, directory: str, record: re.Match[str] | None) -> str:
    """Return the repair for a path the directory does not hold: a record moves, else it leaves."""
    if "/" not in path.removeprefix(directory):
        return (
            f"remove {path} or rename it to a record's name in {directory};"
            f" {directory} holds records and README.md"
        )
    move = f" or move it to {directory}" if record is not None else ""
    return f"remove {path}{move}; {directory} holds records and README.md"


def _record_form_gaps(root: Path, path: str, tracked: frozenset[str]) -> Iterator[ParadigmGap]:
    """Name a record whose front matter lacks its day or whose body writes a status or date line."""
    text = tracked_text(root, path, tracked)
    if text is None or text.splitlines()[:1] != ["---"]:
        return
    try:
        metadata = front_matter_text(text, path)
    except ValueError:
        return
    body = _prose(_body(text))
    fixes = []
    if metadata.get("role") != "decision":
        fixes.append(_role_fix(metadata, path))
    if not _is_day(metadata.get("date")):
        fixes.append("write the day of the decision as date: YYYY-MM-DD in its front matter")
    if labels := sorted({match.lower() for match in _BODY_LABEL.findall(body)}):
        fixes.append(f"remove the {' and '.join(labels)} lines from its body")
    if fixes:
        yield ParadigmGap("decision-record-form", path, f"in {path}, {'; '.join(fixes)}")


def _role_fix(metadata: dict[str, Any], path: str) -> str:
    """Name the fields the docs registry reads once a record's role says decision, where absent."""
    fix = "write role: decision in its front matter"
    missing = []
    if not metadata.get("decision_id"):
        match = _RECORD.fullmatch(posixpath.basename(path))
        number = f"DR-{int(match.group(1)):04d}" if match else "DR-NNNN"
        missing.append(f"decision_id: {number}")
    if not metadata.get("decision_status"):
        missing.append("decision_status")
    return f"{fix}; write {' and '.join(missing)} in its front matter" if missing else fix


def _body(text: str) -> str:
    """Return the text after the front matter's closing line; the reader hands it with LF."""
    return text.partition("\n---\n")[2] if text.startswith("---\n") else text


def _prose(text: str) -> str:
    """Return the text without its code blocks: an example quotes the vocabulary, not the claim."""
    skip = code_block_lines(text)
    return "\n".join(line for index, line in enumerate(text.split("\n")) if index not in skip)


def _is_day(value: object) -> bool:
    if isinstance(value, datetime):
        return False
    if isinstance(value, date):
        return True
    if not isinstance(value, str) or not _DAY.fullmatch(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _index_gaps(
    root: Path, readme: str, tracked: frozenset[str], held: set[int], highest: int
) -> Iterator[ParadigmGap]:
    """Name each number that has no row in the README's table, or whose removed record is due.

    A row is a body row whose first cell begins with the number's identity, linked or not. This
    engine reads the four statuses, so a record that returns with such an engine is due now. A
    held number has a record file under any name; `highest` counts the names in the grammar.
    """
    text = tracked_text(root, readme, tracked)
    body = _body(text) if text is not None else ""
    tokens = markdown_tokens(body) or ()
    rows = [
        (int(match[1]), _row_text(tokens[index:]))
        for index, token in enumerate(tokens)
        if token.type == "tr_open"
        and tokens[index + 1].type == "td_open"
        and (match := _INDEX_ROW.match(tokens[index + 2].content.lstrip("*`_ ")))
    ]
    if due := sorted({number for number, row in rows if number not in held and _RETURNS in row}):
        yield ParadigmGap(
            "decision-record-form",
            readme,
            f"return {_identities(due)} to {posixpath.dirname(readme)}/ as last held, with the"
            f" form's front matter, restored_from and banner, and link each in {readme}'s table",
        )
    listed = {number for number, _ in rows}
    if missing := [number for number in range(1, highest + 1) if number not in listed]:
        numbers = _identities(missing)
        if text is None:
            yield ParadigmGap(
                "decision-record-form",
                readme,
                f"create {readme} with a table and a row for {numbers}",
            )
        else:
            yield ParadigmGap(
                "decision-record-form",
                readme,
                f"add a row to {readme}'s table for {numbers}; a number without a record says why",
            )


def _row_text(tokens: tuple[Token, ...]) -> str:
    """Return the text of the table row that the first token opens."""
    row = itertools.takewhile(lambda token: token.type != "tr_close", tokens)
    return " ".join(token.content for token in row if token.type == "inline")


def _identities(numbers: list[int]) -> str:
    return ", ".join(f"DR-{number:04d}" for number in numbers)
