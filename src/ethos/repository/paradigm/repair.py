"""Deterministic repairs for repository paradigm gaps.

A repair follows from a gap's obligation and its carrier's current text alone. Gaps
that need judgment, and carriers a repair cannot change without guessing, stay
report-only with the report's canonical repair.
"""

import re
import shlex
import tomllib
from typing import TYPE_CHECKING
from typing import Any
from typing import NamedTuple

from packaging.version import Version

from ethos.contracts.branch.roles import RELEASE_KEYS
from ethos.contracts.branch.roles import RELEASE_MIRROR_ACCEPTED_FF
from ethos.contracts.branch.roles import RELEASE_MIRROR_FIELD
from ethos.contracts.branch.roles import ROLE_NAME_FIELDS
from ethos.contracts.branch.roles import SIBLING_WORKTREE_FIELD
from ethos.contracts.branch.roles import BranchRolePolicy
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.gap import linked
from ethos.repository.paradigm.gap import toml_document
from ethos.repository.paradigm.openspec import common_rules_repair
from ethos.repository.paradigm.openspec import schema_repair
from ethos.repository.paradigm.page_repair import departing_relation
from ethos.repository.paradigm.page_repair import departing_state
from ethos.repository.paradigm.page_repair import front_matter
from ethos.repository.paradigm.records import ROOTS
from ethos.repository.paradigm.records import TABLE
from ethos.repository.policy.commit import RETIRED_COMMIT_POLICY_FIELDS
from ethos.repository.release.changelog import new_changelog
from ethos.repository.release.pin import LEGACY_KEY
from ethos.repository.release.pin import PIN_KEY
from ethos.repository.release.pin import bare_entry
from ethos.repository.release.pin import declared_pin
from ethos.repository.toml_layout import render_toml

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Iterable
    from collections.abc import Iterator
    from collections.abc import Mapping
    from collections.abc import Sequence
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import RepositoryParadigm
    from ethos.repository.paradigm.gap import Handler
    from ethos.repository.paradigm.gap import ParadigmGap
    from ethos.repository.paradigm.gap import Repair

_TABLE = re.compile(r"\s*\[\s*([^\[\]]+?)\s*\]\s*(?:#.*)?")
_ARRAY_TABLE = re.compile(r"\s*\[\[\s*([^\[\]]+?)\s*\]\]\s*(?:#.*)?")
_PEERS = re.compile(r"\s*\[\[\s*publication\.peers\s*\]\]\s*(?:#.*)?")
_PEER_KEY = "publication.peers."
_STANDARD_ROLES = BranchRolePolicy()
_UNFIXED = object()
# Fields no reader consults any more, so every value they hold can go. An accepted
# fast-forward mirror can go because its release-mirror gap declares it again.
_RETIRED_FIELDS = frozenset(
    {
        ("branch_roles", SIBLING_WORKTREE_FIELD),
        ("branch_roles", RELEASE_MIRROR_FIELD),
        *(("commit_policy", field) for field in RETIRED_COMMIT_POLICY_FIELDS),
    }
)

# The command that previews every deterministic repair of a repository's paradigm gaps.
REPAIR_PREVIEW = "ethos lane repair-paradigm --json"


class CarrierEdit(NamedTuple):
    """One carrier's current text and its repair; None is an absent or removed carrier."""

    path: str
    before: str | None
    after: str | None


class RepairPlan(NamedTuple):
    """The carrier edits, follow-up commands and report-only gaps derived from one report."""

    edits: tuple[CarrierEdit, ...]
    repaired: tuple[ParadigmGap, ...]
    actions: tuple[str, ...]
    report_only: tuple[ParadigmGap, ...]


def paradigm_repair_plan(
    root: Path, gaps: Iterable[ParadigmGap], requested: Iterable[tuple[str, Handler]] = ()
) -> RepairPlan:
    """Derive every deterministic repair for the gaps, composing edits to one carrier.

    `requested` names the handlers of obligations that a request, not the report, adds.
    """
    paradigm = load_repository_paradigm()
    handlers = {**_HANDLERS, **dict(requested)}
    original: dict[str, str | None] = {}
    working: dict[str, str | None] = {}
    unreadable: set[str] = set()
    repaired: list[ParadigmGap] = []
    actions: list[str] = []
    report_only: list[ParadigmGap] = []
    for gap in gaps:
        handler = handlers.get(gap.obligation)
        path = gap.carrier.partition(":")[0]
        if handler is not None and path not in original and path not in unreadable:
            try:
                original[path] = working[path] = carrier_text(root, path)
            except OSError, UnicodeError:
                unreadable.add(path)
        repair = (
            handler(paradigm, gap, working[path])
            if handler is not None and path not in unreadable
            else None
        )
        if repair is None:
            report_only.append(gap)
            continue
        working[path], action = repair
        repaired.append(gap)
        if action:
            actions.append(action)
    edits = tuple(
        CarrierEdit(path, original[path], text)
        for path, text in working.items()
        if text != original[path]
    )
    # A gap that blocks comes before one that is only reported, each kind in the report's order, so
    # the next action is what a verdict waits on.
    report_only.sort(key=lambda gap: not paradigm.armed(gap.obligation))
    return RepairPlan(edits, tuple(repaired), tuple(actions), tuple(report_only))


def repair_next_action(plan: RepairPlan) -> str:
    """Name the plan's first follow-up command, then the first gap that needs judgment."""
    if plan.actions:
        return plan.actions[0]
    return plan.report_only[0].repair if plan.report_only else ""


def paradigm_next_action(root: Path, gaps: Sequence[ParadigmGap]) -> str:
    """Route to the repair preview when it plans edits, else to its next command or judgment."""
    if not gaps:
        return ""
    plan = paradigm_repair_plan(root, gaps)
    return REPAIR_PREVIEW if plan.edits else repair_next_action(plan) or gaps[0].repair


def carrier_text(root: Path, path: str) -> str | None:
    """Read a carrier's working text as UTF-8 with a leading byte-order mark dropped.

    Only a regular file that no link leads to is read: Git tracks a link, not the text it leads to,
    and another kind of file may never end. Either raises, so its gap stays reported. A missing
    file reads as absent.
    """
    carrier = root / path
    if linked(root, path) or (carrier.exists() and not carrier.is_file()):
        raise OSError(path)
    try:
        return carrier.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return None


def _normalization(paradigm: RepositoryParadigm, gap: ParadigmGap, text: str | None) -> Repair:
    """Make the shared rule the last catch-all pattern and the shared defaults apply to [*]."""
    if gap.carrier == ".gitattributes":
        body = (text or "").rstrip("\n")
        rule = paradigm.normalization.gitattributes
        return (f"{body}\n{rule}\n" if body else f"{rule}\n"), ""
    return _editorconfig(text, paradigm.normalization.editorconfig.model_dump()), ""


def _editorconfig(text: str | None, expected: dict[str, str]) -> str:
    """Set the defaults in the last [*] section, or add one ahead of narrower sections."""
    settings = [f"{key} = {value}" for key, value in expected.items()]
    if text is None or not text.strip():
        return "\n".join(["root = true", "", "[*]", *settings]) + "\n"
    lines = text.rstrip("\n").split("\n")
    headers = [index for index, line in enumerate(lines) if _section(line) is not None]
    sections = [index for index in headers if _section(lines[index]) == "*"]
    if not sections:
        if headers:
            lines[headers[0] : headers[0]] = ["[*]", *settings, ""]
        else:
            lines.extend(["", "[*]", *settings])
        return "\n".join(lines) + "\n"
    start = sections[-1]
    end = next((index for index in headers if index > start), len(lines))
    position = end
    while position > start + 1 and not lines[position - 1].strip():
        position -= 1
    for key, value in expected.items():
        found = next(
            (
                index
                for index in range(start + 1, end)
                if lines[index].partition("=")[0].strip().lower() == key
            ),
            None,
        )
        if found is None:
            lines.insert(position, f"{key} = {value}")
            end += 1
            position += 1
        else:
            lines[found] = f"{key} = {value}"
    return "\n".join(lines) + "\n"


def _section(line: str) -> str | None:
    stripped = line.strip()
    if stripped.startswith("[") and stripped.endswith("]"):
        return stripped[1:-1].strip()
    return None


def _formatter(paradigm: RepositoryParadigm, gap: ParadigmGap, text: str | None) -> Repair | None:
    """Set the formatter setting the report names in the repository's own carrier."""
    path, _, key = gap.carrier.partition(":")
    if not path.endswith(".toml"):
        return None
    carriers = {tool.id: tool.carrier for tool in paradigm.tool}
    formatter = next((item for item in paradigm.formatter if carriers[item.tool] == path), None)
    if formatter is None or text is None:
        return None
    # A declared key is reported only while it is absent, so its repair value is written only then.
    declared = {key: formatter.declared[key]} if key in formatter.declared else {}
    settings = {**formatter.settings, **declared}
    repaired: str | None = text
    for name, value in settings.items():
        if repaired is not None and (not key or name == key):
            repaired = set_toml_value(repaired, name, value)
    if repaired is None:
        return None
    return repaired, f"git add {path}" if repaired == text else ""


def set_toml_value(text: str, key: str, value: object) -> str | None:
    """Set one dotted TOML key in place, keeping comments and every other line.

    None when the edit would change anything but that key, as a line inside a multi-line string.
    """
    *tables, leaf = key.split(".")
    table = ".".join(tables)
    line = render_toml({leaf: value}).rstrip("\n")
    lines = text.rstrip("\n").split("\n")
    headers = [index for index, current in enumerate(lines) if current.lstrip().startswith("[")]
    start = 0
    if table:
        found_table = next((index for index in headers if _table(lines[index]) == table), None)
        if found_table is None:
            lines.extend(["", f"[{table}]", line])
            return _settled(text, lines, key, value)
        start = found_table + 1
    end = next((index for index in headers if index >= start), len(lines))
    found = next((index for index in range(start, end) if _key(lines[index]) == leaf), None)
    if found is not None:
        lines[found] = line + _comment(lines[found])
    else:
        position = end
        while position > start and not lines[position - 1].strip():
            position -= 1
        lines.insert(position, line)
    return _settled(text, lines, key, value)


def _settled(before: str, lines: list[str], key: str, value: object) -> str | None:
    """Keep an edited document that parses and holds the value at its key, and nothing else new.

    When `before` parses, the edited document differs from it in that key alone.
    """
    after = "\n".join(lines) + "\n"
    try:
        edited = tomllib.loads(after)
    except tomllib.TOMLDecodeError:
        return None
    try:
        expected = tomllib.loads(before)
    except tomllib.TOMLDecodeError:
        # A document that did not parse has no other value to keep, and the repair may mend it;
        # the mended one still holds the value at its key, which a line inside a string does not.
        expected = tomllib.loads(after)
    *tables, leaf = key.split(".")
    table: object = expected
    for name in tables:
        table = table.setdefault(name, {}) if isinstance(table, dict) else None
    if not isinstance(table, dict):
        return None
    table[leaf] = value
    return after if edited == expected else None


def _comment(line: str) -> str:
    """Return a key line's trailing comment with the space before it, or nothing.

    A line that does not parse keeps all from its first `#`, since nothing tells its comment apart.
    """
    hashes = [position for position, char in enumerate(line) if char == "#"]
    for index in hashes:
        try:
            tomllib.loads(line[:index])
        except tomllib.TOMLDecodeError:
            continue
        return line[len(line[:index].rstrip()) :].rstrip()
    try:
        tomllib.loads(line)
    except tomllib.TOMLDecodeError:
        return line[len(line[: hashes[0]].rstrip()) :].rstrip() if hashes else ""
    return ""


def _table(line: str) -> str | None:
    match = _TABLE.fullmatch(line)
    return match.group(1) if match else None


def _key(line: str) -> str | None:
    stripped = line.strip()
    if not stripped or stripped.startswith(("#", "[")) or "=" not in stripped:
        return None
    return stripped.partition("=")[0].strip().strip("\"'")


def _peer_blocks(lines: list[str]) -> Iterator[tuple[int, int, dict[str, Any] | None]]:
    """Yield each `[[publication.peers]]` block's header, end and parse; None does not parse."""
    for start in (index for index, line in enumerate(lines) if _PEERS.fullmatch(line)):
        end = _block_end(lines, start)
        try:
            yield start, end, tomllib.loads("\n".join(lines[start + 1 : end]))
        except tomllib.TOMLDecodeError:
            yield start, end, None


def _peer_remote(
    _paradigm: RepositoryParadigm, gap: ParadigmGap, text: str | None
) -> Repair | None:
    """Name one peer's Git remote after the peer and name the matching local rename."""
    identity = gap.carrier.partition(":")[2].removeprefix(_PEER_KEY)
    lines = (text or "").rstrip("\n").split("\n")
    for start, end, peer in _peer_blocks(lines):
        if peer is None:
            return None
        if peer.get("id") != identity:
            continue
        line = render_toml({"git_remote": identity}).rstrip("\n")
        keys = {_key(lines[index]): index for index in range(start + 1, end)}
        if "git_remote" in keys:
            lines[keys["git_remote"]] = line
        else:
            lines.insert(keys["id"] + 1, line)
        previous = peer.get("git_remote")
        action = (
            f"git remote rename {previous} {identity}"
            if isinstance(previous, str) and previous and previous != identity
            else ""
        )
        return "\n".join(lines) + "\n", action
    return None


def _publication_declaration(
    _paradigm: RepositoryParadigm, gap: ParadigmGap, text: str | None
) -> Repair | None:
    """Delete one retired publication field's line, never reading or repeating its value.

    A `[publication]` header left without keys goes: with no sub-table left, together with
    the comments above it, as an emptied workspace table does. The result must parse as the
    declaration without that field; any other shape stays report-only.
    """
    key = gap.carrier.partition(":")[2]
    declared = toml_document(text)
    publication = declared.get("publication") if declared is not None else None
    if declared is None or not isinstance(publication, dict):
        return None
    lines = (text or "").rstrip("\n").split("\n")
    if key.startswith(_PEER_KEY):
        identity, _, field = key.removeprefix(_PEER_KEY).rpartition(".")
        spans = [
            (start, end)
            for start, end, peer in _peer_blocks(lines)
            if peer is not None and peer.get("id", peer.get("provider")) == identity
        ]
        peers = [
            {name: value for name, value in peer.items() if name != field}
            if peer.get("id", peer.get("provider")) == identity
            else peer
            for peer in publication.get("peers", [])
        ]
        expected = {**declared, "publication": {**publication, "peers": peers}}
    else:
        field = key.removeprefix("publication.")
        start = next(
            (index for index, line in enumerate(lines) if _table(line) == "publication"), None
        )
        spans = [] if start is None else [(start, _block_end(lines, start))]
        remaining = {name: value for name, value in publication.items() if name != field}
        expected = (
            {**declared, "publication": remaining}
            if remaining
            else _without(declared, "publication")
        )
    found = [
        index
        for start, end in spans
        for index in range(start + 1, end)
        if _key(lines[index]) == field
    ]
    if len(spans) != 1 or len(found) != 1:
        return None
    del lines[found[0]]
    repaired = "\n".join(lines) + "\n"
    if "publication" not in expected:
        repaired = _without_table(repaired, "publication")
    elif not key.startswith(_PEER_KEY):
        repaired = _without_bare_header(repaired, "publication")
    return _exact(repaired, expected)


def _block_end(lines: list[str], start: int) -> int:
    """Return the index of the next table header after one header, or the end of the text."""
    return next(
        (index for index in range(start + 1, len(lines)) if lines[index].lstrip().startswith("[")),
        len(lines),
    )


def _without_bare_header(text: str, table: str) -> str:
    """Drop a `[table]` header and its blank lines when its block holds no key."""
    lines = text.rstrip("\n").split("\n")
    start = next((index for index, line in enumerate(lines) if _table(line) == table), None)
    if start is None:
        return text
    end = _block_end(lines, start)
    if any(lines[index].strip() for index in range(start + 1, end)):
        return text
    return "\n".join([*lines[:start], *lines[end:]]) + "\n"


def _restated_field(
    paradigm: RepositoryParadigm, gap: ParadigmGap, text: str | None
) -> Repair | None:
    """Delete a workspace field that restates the value the paradigm fixes, or that is retired.

    Any other value needs judgment; a legacy branch name in particular stays until
    closeout has renamed its ref. A table left empty goes with the comments above it.
    """
    table, _, name = gap.carrier.partition(":")[2].partition(".")
    declared = toml_document(text)
    if declared is None:
        return None
    section = declared.get(table)
    if not isinstance(section, dict) or name not in section:
        return None
    if (table, name) not in _RETIRED_FIELDS and section[name] != _fixed(paradigm, table, name):
        return None
    return without_field(text or "", declared, table, name)


def _unread_field(
    _paradigm: RepositoryParadigm, gap: ParadigmGap, text: str | None
) -> Repair | None:
    """Delete a binding field that no reader consults; its gap shows that it is unread.

    A key that a reader consults is reported for its value, which only its author corrects.
    """
    table, _, name = gap.carrier.partition(":")[2].partition(".")
    declared = toml_document(text)
    section = declared.get(table) if declared is not None else None
    unread = isinstance(section, dict) and name in section and name not in RELEASE_KEYS
    if declared is None or not unread:
        return None
    return without_field(text or "", declared, table, name)


def without_field(text: str, declared: Mapping[str, Any], table: str, name: str) -> Repair | None:
    """Delete one field on a line of its own; a table left empty goes with its comments."""
    section = declared[table]
    lines = text.rstrip("\n").split("\n")
    start = next((index for index, line in enumerate(lines) if _table(line) == table), len(lines))
    end = _block_end(lines, start)
    found = [index for index in range(start + 1, end) if _key(lines[index]) == name]
    # Only a field on exactly one line of its own table is deleted. Any other shape leaves
    # the text as it was, which the comparison below refuses.
    repaired = "\n".join(line for index, line in enumerate(lines) if found != [index]) + "\n"
    remaining = {key: value for key, value in section.items() if key != name}
    if not remaining:
        repaired = _without_table(repaired, table)
    return _exact(
        repaired, {**declared, table: remaining} if remaining else _without(declared, table)
    )


def _absent_changelog(
    _paradigm: RepositoryParadigm, _gap: ParadigmGap, text: str | None
) -> Repair | None:
    """Seed a missing changelog with the blueprint every new one starts from.

    An existing changelog is its author's, so only its absence is repaired.
    """
    return (new_changelog(), "") if text is None else None


def release_age_fill(repo: Path) -> Handler:
    """Fill a resolver's own setting with the value its gap names; any other gap is its author's.

    uv's setting changes what a lock may hold, so its fill names the relock, run in the repository
    under Mise's environment, which may bind the settings file that uv reads.
    """
    relock = shlex.join(("mise", "--cd", str(repo), "exec", "--", "uv", "lock"))

    def fill(_paradigm: RepositoryParadigm, gap: ParadigmGap, text: str | None) -> Repair | None:
        key, _, wanted = gap.carrier.partition(":")[2].partition("=")
        repaired = set_toml_value(text, key, wanted) if wanted and text is not None else None
        if repaired is None:
            return None
        # An empty carrier gains its lines and no blank line around them.
        created = repaired if text else repaired.strip("\n") + "\n"
        return created, relock if key.endswith("exclude-newer") else ""

    return fill


def _record_binding(
    paradigm: RepositoryParadigm, gap: ParadigmGap, text: str | None
) -> Repair | None:
    """Declare the profile's record roots, or retire `[artifacts]` once the profile holds them."""
    detail = gap.carrier.partition(":")[2]
    name, _sep, roots = detail.partition("=")
    if name == ROOTS and roots and text is not None:
        repaired = set_toml_value(text, ROOTS, roots.split(","))
        return None if repaired is None else (repaired, "")
    return _unread_table(paradigm, gap, text) if detail == TABLE else None


def _unread_table(
    _paradigm: RepositoryParadigm, gap: ParadigmGap, text: str | None
) -> Repair | None:
    """Delete every header block of a binding table that no reader consults."""
    table = gap.carrier.partition(":")[2]
    declared = toml_document(text)
    if declared is None or table not in declared:
        return None
    return _exact(_without_table(text or "", table), _without(declared, table))


def _release_mirror(
    _paradigm: RepositoryParadigm, _gap: ParadigmGap, text: str | None
) -> Repair | None:
    """Declare the accepted fast-forward mirror in the release binding's `[release]` table."""
    if text is None or not text.strip():
        return render_toml({"release": {"mirror": RELEASE_MIRROR_ACCEPTED_FF}}), ""
    repaired = set_toml_value(text, "release.mirror", RELEASE_MIRROR_ACCEPTED_FF)
    return None if repaired is None else (repaired, "")


def with_bare_entry(current: str | None, release: str) -> str | None:
    """Merge the release's bare entry into Mise configuration text, keeping every other line.

    None when the text selects another release or form, or cannot take the entry without losing a
    line: the merge adds the pin and its setting and replaces nothing.
    """
    entry = bare_entry(release)
    if not current:
        return entry
    planned: str | None = current
    try:
        declared = tomllib.loads(current)
        for table, values in tomllib.loads(entry).items():
            for key, value in values.items():
                held = declared.get(table, {})
                if key not in held:
                    planned = planned and set_toml_value(planned, f"{table}.{key}", value)
                elif held[key] != value:
                    return None
        return planned if planned and declared_pin(planned) == declared_pin(entry) else None
    except TypeError, ValueError:
        return None


def pin_move(text: str, release: str, relock: str) -> Repair | None:
    """Declare the release's bare entry where the text holds an older selection or none.

    An older bare pin is set in place, and the `http:ethos` table goes with its sub-tables; every
    other key stays. A pin with options is its author's, and a selection of a newer release is
    never moved down.
    """
    try:
        pin = declared_pin(text)
    except ValueError:
        return None
    if pin is None:
        cleared: str | None = text
    elif Version(pin.version) > Version(release):
        return None
    elif pin.form == "http":
        cleared = _without_table(text, f'tools."{LEGACY_KEY}"')
    else:
        cleared = set_toml_value(text, f"tools.{PIN_KEY}", release) if pin.bare else None
    moved = None if cleared is None else with_bare_entry(cleared, release)
    return None if moved is None else (moved, relock)


def _without_table(text: str, table: str) -> str:
    """Drop every header block of one top-level table and the comment lines directly above it."""
    lines = text.rstrip("\n").split("\n")
    starts = [index for index, line in enumerate(lines) if line.lstrip().startswith("[")]
    dropped: set[int] = set()
    for position, start in enumerate(starts):
        name = _header(lines[start])
        if name is None or (name != table and not name.startswith(f"{table}.")):
            continue
        first = start
        while first and lines[first - 1].lstrip().startswith("#"):
            first -= 1
        dropped.update(
            range(first, starts[position + 1] if position + 1 < len(starts) else len(lines))
        )
    kept: list[str] = []
    for index, line in enumerate(lines):
        if index not in dropped and (line.strip() or (kept and kept[-1].strip())):
            kept.append(line)
    while kept and not kept[-1].strip():
        kept.pop()
    return "\n".join(kept) + "\n" if kept else ""


def _header(line: str) -> str | None:
    """Return the table a `[table]` or `[[table]]` header line names."""
    match = _TABLE.fullmatch(line) or _ARRAY_TABLE.fullmatch(line)
    return match.group(1) if match else None


def _without(declared: Mapping[str, Any], table: str) -> dict[str, Any]:
    return {key: value for key, value in declared.items() if key != table}


def _exact(repaired: str, expected: Mapping[str, Any]) -> Repair | None:
    """Keep a repair only when the repaired text parses as exactly the expected binding.

    A binding left with no declaration is removed rather than kept empty.
    """
    return ((repaired if expected else None), "") if toml_document(repaired) == expected else None


def _fixed(paradigm: RepositoryParadigm, table: str, name: str) -> object:
    """Return the value the paradigm fixes for one workspace field, or one nothing equals."""
    if table == "branch_roles" and name in ROLE_NAME_FIELDS:
        return getattr(_STANDARD_ROLES, name)
    if (table, name) == ("commit_policy", "subject_pattern"):
        return paradigm.commit.subject_pattern()
    return _UNFIXED


# The repairs a reporting obligation offers only when a request names it (`--fill <obligation>`):
# each changes more than its carrier (a lock, a runner selection), so no plan carries it unasked,
# and without the request the obligation's gaps are named and left.
ON_REQUEST: dict[str, Callable[[Path], Handler]] = {"release-age": release_age_fill}

_HANDLERS: dict[str, Handler] = {
    "text-normalization": _normalization,
    "formatter-setting": _formatter,
    "front-matter": front_matter,
    "document-state-departed": departing_state,
    "document-relation-departed": departing_relation,
    "peer-remote": _peer_remote,
    "publication-declaration": _publication_declaration,
    "branch-roles": _restated_field,
    "commit-grammar": _restated_field,
    "commit-signature": _restated_field,
    "openspec-schema": schema_repair,
    "openspec-rules": common_rules_repair,
    "workspace-binding": _unread_table,
    "changelog": _absent_changelog,
    "record-binding": _record_binding,
    "release-binding": _unread_field,
    "rules-binding": _unread_table,
    "release-mirror": _release_mirror,
}
