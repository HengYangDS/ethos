"""Tell what a rebuild may change in a text or a tree from what it may not, without the key.

A tree keeps every mode and name, and only a rewritten object takes another ID. A file keeps its
lines: each is the same, or differs by markers and numbers over declared items, by the new ID of a
quoted original or by the digest of a changed file. A message may also lose a whole trailer or its
closing paragraph, and no other line. Whether a TOML, YAML or JSON file keeps its value types is
asked apart, before the new IDs are known: one that is all digits may later be read as a number.
"""

import json
import re
import tomllib
from bisect import bisect_left
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

import yaml

from ethos.adapters.repo.commit.rebuild.originals import GITLINK
from ethos.contracts.digest import text_sha256
from ethos.contracts.outcome import require
from ethos.repository.paradigm.peer_identity import aligned
from ethos.repository.paradigm.peer_identity import trailer_line

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Mapping

    from ethos.adapters.repo.commit.rebuild.originals import History
    from ethos.repository.paradigm.peer_identity import Sighting

# A quoted ID or digest: at least 7 hex characters in either case, bounded by non-hex ones or by an
# encoded or escaped character before them.
QUOTE = re.compile(
    r"(?:(?<![0-9A-Fa-f%])(?<!\\[ux])|(?<=%(?!25)[0-9A-Fa-f]{2})|(?<=%25[0-9A-Fa-f]{2})"
    r"|(?<=\\x[0-9A-Fa-f]{2})|(?<=\\u[0-9A-Fa-f]{4}))[0-9A-Fa-f]{7,64}(?![0-9A-Fa-f])"
)
# Where decimal digits that begin an original's ID are read as one: a message, or one of these.
_PROSE = frozenset({".md", ".markdown", ".rst"})
_PARSERS: Mapping[str, Callable[[str], object]] = {
    ".json": json.loads,
    ".toml": tomllib.loads,
    ".yaml": lambda text: list(yaml.safe_load_all(text)),
    ".yml": lambda text: list(yaml.safe_load_all(text)),
}
# What the parsers raise over a file they cannot read, PyYAML's own constructors included.
_UNPARSED = (
    ValueError,
    TypeError,
    LookupError,
    AttributeError,
    OverflowError,
    RecursionError,
    yaml.YAMLError,
)


def numbers_stay(path: str) -> bool:
    """Whether decimal digits alone are a number in this file: it is neither a message nor prose."""
    return bool(path) and PurePosixPath(path).suffix.lower() not in _PROSE


def value_types_differ(path: str, before: str, after: str) -> bool:
    """Whether a file that parsed no longer does, or holds other value types in its places."""
    parse = _PARSERS.get(PurePosixPath(path).suffix.lower())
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
    mapping = TextMapping(pairs, digests)
    kept = all(mapping.keeps(texts[old], made[new]) for old, new in changed.items())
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


class TextMapping:
    """Judge one text by the pairs of quoted originals and the digests of changed files."""

    def __init__(self, pairs: Mapping[str, str], digests: Mapping[str, str]) -> None:
        self._originals, self._pairs, self._digests = sorted(pairs), pairs, digests

    def keeps(self, before: Sighting, after: str) -> bool:
        """Whether a rebuild may have made this text of that file or message."""
        return (self._keeps_file if before.path else self._keeps_message)(before, after)

    def _keeps_file(self, before: Sighting, after: str) -> bool:
        """Whether every line stands where it stood, its end included."""
        lines, made = before.text.splitlines(keepends=True), after.splitlines(keepends=True)
        return len(lines) == len(made) and all(map(self._same, lines, made, strict=True))

    def _keeps_message(self, before: Sighting, after: str) -> bool:
        """Whether only trailers and the closing paragraph are gone, blank lines aside."""
        may_go = {*before.trailers, *before.closing.splitlines()}
        left = [line for line in after.splitlines() if line.strip()]
        for line in filter(str.strip, before.text.splitlines()):
            if left and self._same(line, left[0]):
                left.pop(0)
            elif not {line, trailer_line(line)} & may_go:
                return False
        return not left

    def _same(self, before: str, after: str) -> bool:
        """Whether one line may have become the other, its decimal digits read as IDs or as numbers.

        One file may stand at two paths, of which one alone is prose, so its path does not tell.
        """
        return before == after or any(
            mapped == after or aligned(mapped, after) is not None
            for mapped in (self._mapped(before, after, numbers=stay) for stay in (False, True))
        )

    def _mapped(self, before: str, after: str, *, numbers: bool) -> str:
        def renamed(match: re.Match[str]) -> str:
            token = match.group()
            if numbers and token.isdigit():
                return token
            name = self._name(token.lower())[: len(token)]
            name = name.upper() if token.isupper() else name
            return name if name and name in after else token

        return QUOTE.sub(renamed, before)

    def _name(self, token: str) -> str:
        """Return the digest or the ID that took a token's place, or nothing."""
        if token in self._digests:
            return self._digests[token]
        at = bisect_left(self._originals, token)
        found = self._originals[at] if at < len(self._originals) else ""
        return self._pairs[found] if found.startswith(token) else ""
