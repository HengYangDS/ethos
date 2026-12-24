"""Walk a history rebuild's originals once: every message and every blob that they reach.

Commits come oldest first, each followed by the blobs that it reaches first, in tree order, so a
blob held at two paths or kept across a rename is read once, at the first commit and path that
reach it, and a merge adds only what its own tree first holds. An annotated tag, and each tag that
it targets, adds its own message without its signature. Each message also carries the trailers
that `git interpret-trailers --parse` finds in it and its closing paragraph, the last one before
those trailers. A gitlink has no bytes to read, and text keeps every byte through
`surrogateescape`. What a binary file holds as UTF-16 or UTF-32 is scanned as well. The same walk
keeps how the objects link and what readiness judges beside the scanned bytes: each commit's and
tag's header and each tree's entries, whose whole paths `tree_paths` reads.
"""

import re
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import object_types
from ethos.adapters.repo.git_object import read_objects
from ethos.adapters.repo.git_object import tag_message
from ethos.contracts.outcome import require
from ethos.repository.paradigm.peer_identity import Sighting

if TYPE_CHECKING:
    from collections.abc import Collection
    from collections.abc import Iterable
    from collections.abc import Iterator
    from collections.abc import Mapping
    from pathlib import Path

    from ethos.adapters.repo.git_object import ObjectType

# Paragraphs are separated by a line that holds nothing but blanks.
_PARAGRAPH = re.compile(r"\n[ \t]*\n")
# Text in UTF-16 or UTF-32, in either byte order: its zero bytes stand in step. To drop every zero
# byte instead would join the strings that a program file keeps apart by one. The shortest item, a
# path such as `a/b`, has three characters. Each form is searched alone, since one may start a byte
# early on the other's text.
_WIDE = tuple(
    re.compile(shape % rb"[\t\n\r -~]")
    for shape in (rb"(?:%b\0){3,}", rb"(?:\0%b){3,}", rb"(?:%b\0{3}){3,}", rb"(?:\0{3}%b){3,}")
)
GITLINK = "160000"
# The entry modes that hold text: a tree or a gitlink names another object, never a text.
_BLOB_MODES = frozenset({"100644", "100755", "120000"})
# Where decimal digits that begin an original's ID are read as one: a message, or one of these.
_PROSE = frozenset({".md", ".markdown", ".rst"})
# The header fields that name a commit's tree and parents, or a tag's target, in that order.
_LINKS = frozenset({"tree", "parent", "object"})


@dataclass(frozen=True, slots=True)
class History:
    """What one walk of the originals reached, and how its objects link.

    `links` maps a commit to its tree and then its parents, a tree to its entries' objects without
    gitlinks, and a tag to its target; `commits` lists the commits oldest first; `headers` holds
    each commit's and tag's header, and `entries` each tree's modes, names and objects.
    """

    sightings: list[Sighting]
    commits: list[str]
    links: dict[str, tuple[str, ...]]
    headers: dict[str, str]
    entries: dict[str, tuple[tuple[str, str, str], ...]]


def original_sightings(root: Path, revisions: tuple[str, ...]) -> list[Sighting]:
    """Return each message and blob that the revisions reach, once each, in walk order."""
    return original_history(root, revisions).sightings


def original_history(root: Path, revisions: tuple[str, ...]) -> History:
    """Walk every object that the revisions reach once, in walk order.

    Every revision must peel to a commit: a tag of a tree or a blob has no commit and path that a
    witness could name.
    """
    peeled = object_types(root, tuple(f"{revision}^{{}}" for revision in revisions))
    require(set(peeled.values()) <= {"commit"}, "rebuild_original_unplaced")
    listed = run_git(
        root,
        "rev-list",
        "--objects",
        "--in-commit-order",
        "--reverse",
        "--topo-order",
        "--stdin",
        stdin="".join(f"{revision}\n" for revision in revisions).encode(),
        text=False,
    ).stdout
    rows = [row.decode("utf-8", "surrogateescape").partition(" ") for row in listed.split(b"\n")]
    named = [(oid, name) for oid, _space, name in rows if oid]
    wanted = list(_placed(named, object_types(root, tuple(oid for oid, _name in named))))
    payloads = read_objects(
        root, tuple(row[0] for row in wanted), kind=tuple(row[1] for row in wanted)
    )
    history = History([], [], {}, {}, {})
    for row, payload in zip(wanted, payloads, strict=True):
        _keep(root, history, row, payload)
    return history


def _keep(
    root: Path, history: History, row: tuple[str, ObjectType, str, str], payload: bytes
) -> None:
    """Keep a tree's links and names, a header and its links, and every scanned text."""
    oid, kind = row[:2]
    if kind == "tree":
        entries = tuple(tree_entries(payload, len(oid) // 2))
        history.links[oid] = tuple(item for mode, _name, item in entries if mode != GITLINK)
        history.entries[oid] = entries
        return
    if kind != "blob":
        header = payload.partition(b"\n\n")[0].decode("utf-8", "surrogateescape")
        history.headers[oid] = header
        fields = (line.partition(" ") for line in header.split("\n"))
        history.links[oid] = tuple(value for name, _, value in fields if name in _LINKS)
        history.commits.extend((oid,) if kind == "commit" else ())
    history.sightings.append(_sighting(root, row, payload))


def tree_entries(payload: bytes, width: int) -> Iterator[tuple[str, str, str]]:
    """Each tree entry's mode, name and object, read from Git's binary tree format."""
    offset = 0
    while offset < len(payload):
        space = payload.index(b" ", offset)
        end = payload.index(b"\0", space)
        name = payload[space + 1 : end].decode("utf-8", "surrogateescape")
        mode = payload[offset:space].decode("ascii")
        yield mode, name, payload[end + 1 : end + 1 + width].hex()
        offset = end + 1 + width


def _sighting(root: Path, row: tuple[str, ObjectType, str, str], payload: bytes) -> Sighting:
    """Read a blob whole; a message also with Git's own trailers and its closing paragraph."""
    oid, kind, holder, path = row
    if kind == "blob":
        return Sighting(oid, holder, path, _file_text(payload))
    message = payload.partition(b"\n\n")[2] if kind == "commit" else tag_message(payload)
    return message_sighting(root, oid, message)


def _file_text(payload: bytes) -> str:
    """Read a file's text, with what a binary file holds as UTF-16 or UTF-32 on lines after it."""
    if b"\0" not in payload:
        return payload.decode("utf-8", "surrogateescape")
    wide = (run.replace(b"\0", b"") for form in _WIDE for run in form.findall(payload))
    return b"\n".join((payload, *wide)).decode("utf-8", "surrogateescape")


def message_sighting(root: Path, oid: str, message: bytes) -> Sighting:
    """Read a commit's or tag's message with Git's own trailers and its closing paragraph."""
    parsed = run_git(
        root, "interpret-trailers", "--parse", "--no-divider", stdin=message, text=False
    ).stdout.decode("utf-8", "surrogateescape")
    trailers = tuple(line for line in parsed.splitlines() if line)
    text = message.decode("utf-8", "surrogateescape")
    paragraphs = [part.strip("\n") for part in _PARAGRAPH.split(text) if part.strip()]
    closing = paragraphs[-1 - bool(trailers)] if len(paragraphs) > bool(trailers) else ""
    return Sighting(oid, oid, "", text, trailers, closing)


def _placed(
    named: list[tuple[str, str]], types: dict[str, str]
) -> Iterator[tuple[str, ObjectType, str, str]]:
    """Place each object: a message names its own object, a blob its first commit and path.

    A tree is read for its links and names, never scanned; a blob that no commit reaches first
    cannot be placed.
    """
    holder = ""
    for oid, name in named:
        kind = types[oid]
        if kind == "blob":
            require(holder, "rebuild_original_unplaced")
            yield oid, "blob", holder, name
        elif kind == "commit":
            holder = oid
            yield oid, "commit", oid, ""
        elif kind == "tag":
            yield oid, "tag", oid, ""
        elif kind == "tree":
            yield oid, "tree", oid, ""


def reached_objects(links: Mapping[str, tuple[str, ...]], starts: Iterable[str]) -> set[str]:
    """Return every object that the starts reach by Git's own links, themselves included."""
    pending, reached = list(starts), set[str]()
    while pending:
        oid = pending.pop()
        if oid not in reached:
            reached.add(oid)
            pending.extend(links.get(oid, ()))
    return reached


def tree_paths(history: History, commits: Collection[str]) -> set[str]:
    """Return every whole path in these commits' trees, reading each tree once at each place."""
    pending = [(history.links[commit][0], "") for commit in commits]
    read: set[tuple[str, str]] = set()
    paths: set[str] = set()
    while pending:
        if (at := pending.pop()) in read:
            continue
        read.add(at)
        for _mode, name, oid in history.entries[at[0]]:
            path = at[1] + name
            if oid in history.entries:
                pending.append((oid, f"{path}/"))
            else:
                paths.add(path)
    return paths


def number_files(history: History) -> frozenset[str]:
    """Return each file with a name that is not prose somewhere: its decimal digits are numbers."""
    rows = (row for entries in history.entries.values() for row in entries)
    return frozenset(
        oid
        for mode, name, oid in rows
        if mode in _BLOB_MODES and PurePosixPath(name).suffix.lower() not in _PROSE
    )


def reaching(history: History, holders: Collection[str]) -> frozenset[str]:
    """Every walked commit and tag that reaches an object in `holders`, its own message included.

    A tree reaches what its entries reach, a commit what its tree and its parents reach, and a tag
    what its target reaches.
    """
    trees: dict[str, bool] = {}

    def tree(oid: str) -> bool:
        if oid not in trees:
            trees[oid] = any(
                item in holders or (item in history.entries and tree(item))
                for item in history.links.get(oid, ())
            )
        return trees[oid]

    reached: set[str] = set()
    for commit in history.commits:
        top, *parents = history.links[commit]
        if commit in holders or tree(top) or any(parent in reached for parent in parents):
            reached.add(commit)
    commits = set(history.commits)

    def tag(oid: str) -> bool:
        target = history.links[oid][0]
        return oid in holders or target in reached or (target not in commits and tag(target))

    return frozenset(reached | {oid for oid in history.headers if oid not in commits and tag(oid)})
