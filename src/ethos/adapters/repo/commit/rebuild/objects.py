"""Write a planned rewrite's objects: each blob, tree, signed commit and signed tag, once.

An object is written after everything that it names, so its bytes are final when it is made. A
commit keeps its author, committer, dates and every other header but its signature, and a tag its
name and tagger; only links, quotes and declared items change. Blob and tree names are computed
from their bytes and written in batches. A run that continues an interrupted one takes a commit or
tag that is already signed over the same bytes instead of signing again.
"""

import hashlib
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from ethos.adapters.repo.commit.history import signed_once
from ethos.adapters.repo.commit.history import signed_payloads
from ethos.adapters.repo.commit.rebuild.originals import tree_entries
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import read_objects
from ethos.adapters.repo.git_object import unsigned_commit_payload
from ethos.contracts.digest import text_sha256
from ethos.contracts.outcome import require
from ethos.repository.paradigm.parameters import seconds

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ethos.adapters.repo.commit.rebuild.originals import History
    from ethos.adapters.repo.commit.rebuild.transform import Rewrite
    from ethos.adapters.repo.git_object import ObjectType

_LINKS = frozenset({b"tree", b"parent", b"object"})
_BATCH = 2000


def write_rewrite(
    root: Path, history: History, rewrite: Rewrite, *, recover: bool = False
) -> dict[str, str]:
    """Write every changed object and return its new name by its old one; no ref moves."""
    kinds = {oid: _kind(history, oid) for oid in rewrite.order if oid in rewrite.changed}
    raw = _framed(root, kinds)
    sightings = {item.oid: item for item in history.sightings}
    signed = signed_payloads(root) if recover else {}
    writer = _Writer(root)
    names: dict[str, str] = {}
    named: dict[str, str] = {}
    for oid, kind in kinds.items():
        if kind == "tree":
            names[oid] = writer.add(kind, _tree(raw[oid], names))
            continue
        text = rewrite.text(sightings[oid], named)
        data = text.encode("utf-8", "surrogateescape")
        if kind == "blob":
            names[oid], named[oid] = writer.add(kind, data), text_sha256(text)
        else:
            closed = b"" if kind == "commit" or data.endswith(b"\n") else b"\n"
            payload = renamed_header(raw[oid], names) + b"\n\n" + data + closed
            names[oid] = named[oid] = signed_once(root, payload, signed, kind=kind)
    writer.flush()
    return names


def _framed(root: Path, kinds: Mapping[str, ObjectType]) -> dict[str, bytes]:
    """Read each changed tree, commit and tag as Git keeps it; the walk already holds the texts."""
    framed = {oid: kind for oid, kind in kinds.items() if kind != "blob"}
    payloads = read_objects(root, tuple(framed), kind=tuple(framed.values()))
    return dict(zip(framed, payloads, strict=True))


def _kind(history: History, oid: str) -> ObjectType:
    if oid in history.names:
        return "tree"
    if oid not in history.headers:
        return "blob"
    return "commit" if history.headers[oid].startswith("tree ") else "tag"


def renamed_header(raw: bytes, names: Mapping[str, str]) -> bytes:
    """Return a commit's or tag's header without its signature, each link renamed."""
    header = unsigned_commit_payload(raw).partition(b"\n\n")[0]
    fields = (line.partition(b" ") for line in header.split(b"\n"))
    return b"\n".join(
        b" ".join((name, names.get(value.decode(), value.decode()).encode()))
        if name in _LINKS
        else name + space + value
        for name, space, value in fields
    )


def _tree(raw: bytes, names: Mapping[str, str]) -> bytes:
    """Return a tree with each rewritten entry's new object; modes, names and order stay."""
    width = len(next(iter(names))) // 2
    return b"".join(
        b"%b %b\0%b"
        % (mode, name.encode("utf-8", "surrogateescape"), bytes.fromhex(names.get(oid, oid)))
        for mode, name, oid in tree_entries(raw, width)
    )


class _Writer:
    """Name blobs and trees from their bytes and write them with one native call per batch."""

    def __init__(self, root: Path) -> None:
        self._root = root
        self._format = run_git(root, "rev-parse", "--show-object-format").stdout.strip()
        self._pending: dict[str, dict[str, bytes]] = {"blob": {}, "tree": {}}

    def add(self, kind: str, data: bytes) -> str:
        framed = b"%b %d\0%b" % (kind.encode(), len(data), data)
        oid = hashlib.new(self._format, framed, usedforsecurity=False).hexdigest()
        self._pending[kind][oid] = data
        if sum(map(len, self._pending.values())) >= _BATCH:
            self.flush()
        return oid

    def flush(self) -> None:
        """Write what is pending; Git must give each object the name computed here."""
        for kind, wanted in self._pending.items():
            with tempfile.TemporaryDirectory(
                prefix="ethos-rebuild-", dir=git_common_dir(self._root)
            ) as directory:
                paths = [Path(directory, oid) for oid in wanted]
                for path in paths:
                    path.write_bytes(wanted[path.name])
                written = run_git(
                    self._root,
                    *("hash-object", "-w", "-t", kind, "--no-filters", "--stdin-paths"),
                    stdin="".join(f"{path}\n" for path in paths),
                    timeout=seconds("git_history"),
                ).stdout.split()
            require(written == list(wanted), "rebuild_object_name_mismatch")
            wanted.clear()
