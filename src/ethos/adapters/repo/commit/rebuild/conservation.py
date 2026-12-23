"""Tell what a rebuild may change in a text or a tree from what it may not, without the key.

A tree keeps every mode and name, and only a rewritten object takes another ID. A file keeps its
lines: each is the same, or differs by markers and numbers over declared items, by the new ID of a
quoted original or by the digest of a changed file. A message may also lose whole lines, where a
declared trailer or closing paragraph stood. A file that parsed as TOML, YAML or JSON still does,
with the same value types.
"""

import json
import re
import tomllib
from bisect import bisect_left
from itertools import starmap
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

import yaml

from ethos.adapters.repo.commit.rebuild.originals import GITLINK
from ethos.contracts.digest import text_sha256
from ethos.contracts.outcome import require
from ethos.repository.paradigm.peer_identity import aligned

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Mapping

    from ethos.adapters.repo.commit.rebuild.originals import History

_TOKEN = re.compile(r"[0-9A-Fa-f]{7,64}")
_PARSERS: Mapping[str, Callable[[str], object]] = {
    ".json": json.loads,
    ".toml": tomllib.loads,
    ".yaml": lambda text: list(yaml.safe_load_all(text)),
    ".yml": lambda text: list(yaml.safe_load_all(text)),
}
_UNPARSED = (ValueError, RecursionError, yaml.YAMLError)


def value_types_differ(path: str, before: str, after: str) -> bool:
    """Whether a file that parsed no longer does, or holds other value types in its places."""
    parse = _PARSERS.get(PurePosixPath(path).suffix)
    if parse is None:
        return False
    try:
        types = _types(parse(before))
    except _UNPARSED:
        return False
    try:
        return _types(parse(after)) != types
    except _UNPARSED:
        return True


def _types(value: object) -> object:
    """Return a parsed value's types in place; a key is a name, which a rebuild may map."""
    if isinstance(value, dict):
        return [_types(item) for item in value.values()]
    if isinstance(value, list):
        return tuple(_types(item) for item in value)
    return type(value)


def require_conserved(before: History, after: History, pairs: Mapping[str, str]) -> None:
    """Follow every pair through its tree and require that only what may change did."""
    image = _images(before, after, pairs)
    texts = {item.oid: item for item in before.sightings}
    made = {item.oid: item.text for item in after.sightings}
    changed = {old: new for old, new in image.items() if old in texts and old != new}
    digests = {
        text_sha256(texts[old].text): text_sha256(made[new])
        for old, new in changed.items()
        if old not in before.headers
    }
    mapping = _Mapping(sorted(pairs), pairs, digests)
    for old, new in changed.items():
        message = old in before.headers
        kept = mapping.keeps(texts[old].text, made[new], message=message)
        require(kept, "rebuild_text_not_conserved")


def _images(before: History, after: History, pairs: Mapping[str, str]) -> dict[str, str]:
    """Map each object under the pairs to the one that took its place, always the same one."""
    image = dict(pairs)
    commits = set(before.commits)
    pending = [
        (before.links[old][0], after.links[new][0]) for old, new in pairs.items() if old in commits
    ]
    while pending:
        old, new = pending.pop()
        if old in image or old == new:
            require(image.setdefault(old, new) == new, "rebuild_object_ambiguous")
            continue
        image[old] = new
        rows, made = before.entries.get(old, ()), after.entries.get(new, ())
        require(list(map(_place, rows)) == list(map(_place, made)), "rebuild_tree_not_conserved")
        pending += [
            (row[2], now[2]) for row, now in zip(rows, made, strict=True) if row[0] != GITLINK
        ]
    return image


def _place(row: tuple[str, str, str]) -> tuple[str, ...]:
    """Return what a rebuild keeps of a tree entry: its mode and name, and a gitlink's commit."""
    return row if row[0] == GITLINK else row[:2]


class _Mapping:
    """Judge one text by the pairs of quoted originals and the digests of changed files."""

    def __init__(
        self, originals: list[str], pairs: Mapping[str, str], digests: Mapping[str, str]
    ) -> None:
        self._originals, self._pairs, self._digests = originals, pairs, digests

    def keeps(self, before: str, after: str, *, message: bool) -> bool:
        """Whether every line that is left stood in the text before, in the same order."""
        lines, made = before.splitlines(keepends=True), after.splitlines(keepends=True)
        if not message:
            paired = zip(lines, made, strict=False)
            return len(lines) == len(made) and all(starmap(self._same, paired))
        rest = iter([line.rstrip("\r\n") for line in lines if line.strip()])
        left = [line.rstrip("\r\n") for line in made if line.strip()]
        return all(any(self._same(line, now) for line in rest) for now in left)

    def _same(self, before: str, after: str) -> bool:
        if before == after:
            return True

        def renamed(match: re.Match[str]) -> str:
            token = match.group()
            name = self._name(token.lower())[: len(token)]
            name = name.upper() if token.isupper() else name
            return name if name and name in after else token

        mapped = _TOKEN.sub(renamed, before)
        return mapped == after or aligned(mapped, after) is not None

    def _name(self, token: str) -> str:
        """Return the digest or the ID that took a token's place, or nothing."""
        if token in self._digests:
            return self._digests[token]
        at = bisect_left(self._originals, token)
        found = self._originals[at] if at < len(self._originals) else ""
        return self._pairs[found] if found.startswith(token) else ""
