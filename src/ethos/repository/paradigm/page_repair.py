"""Deterministic repairs of a page's front matter and its departing vocabulary.

The repairs here edit one leading YAML block line by line: the state, its visible `Status:`
claim, and the retired `canonical_for` relation. Everything below the block stays as written.
"""

import re
from typing import TYPE_CHECKING

from ethos.repository.policy.references.markdown import markdown_tokens

if TYPE_CHECKING:
    from ethos.contracts.paradigm.declaration import RepositoryParadigm
    from ethos.repository.paradigm.gap import ParadigmGap
    from ethos.repository.paradigm.gap import Repair

_BLOCK_SCALAR = frozenset({"|", ">", "|-", ">-", "|+", ">+"})


def front_matter(
    _paradigm: RepositoryParadigm, _gap: ParadigmGap, text: str | None
) -> Repair | None:
    """Remove the <!-- and --> lines that wrap a document's leading YAML front matter."""
    lines = list((text or "").split("\n"))
    if lines[:2] != ["<!--", "---"]:
        return None
    closing = next((index for index in range(2, len(lines)) if lines[index] == "---"), None)
    if closing is None or lines[closing + 1 : closing + 2] != ["-->"]:
        return None
    return "\n".join([*lines[1 : closing + 1], *lines[closing + 2 :]]), ""


def departing_state(
    paradigm: RepositoryParadigm, _gap: ParadigmGap, text: str | None
) -> Repair | None:
    """Write the lifecycle state, and the visible Status claim that repeated the old one."""
    lines = list((text or "").split("\n"))
    end = _front_matter_end(lines)
    if end is None:
        return None
    for index in range(1, end):
        name, separator, value = lines[index].partition(":")
        # Only the block's own top-level key is the page's state; a nested key is its parent's.
        if name != "state" or not separator:
            continue
        target = paradigm.documents.departing_target(_unquote(value.strip()))
        if target is not None:
            lines[index] = f"state: {target}"
            break
    else:
        return None
    return "\n".join(_visible_status(paradigm, lines, end)), ""


def _visible_status(paradigm: RepositoryParadigm, lines: list[str], end: int) -> list[str]:
    """Return the body with its visible Status claim on the lifecycle target it now holds.

    An example, fenced or indented, quotes the vocabulary; it is the page's text, not its claim,
    which is why the report and the repair read the same parse.
    """
    skip = {
        line
        for block in markdown_tokens("\n".join(lines)) or ()
        if block.type in {"fence", "code_block"} and block.map
        for line in range(*block.map)
    }
    for index in range(end + 1, len(lines)):
        line = lines[index]
        stripped = line.lstrip()
        if index in skip or not stripped.startswith("Status:"):
            continue
        indent = line[: len(line) - len(stripped)]
        word, _, tail = stripped.removeprefix("Status:").strip().partition(" ")
        bare = word.rstrip(".;,")
        target = paradigm.documents.departing_target(bare)
        if target is None:
            continue
        lines[index] = f"{indent}Status: {target}{word[len(bare) :]}{f' {tail}' if tail else ''}"
    return lines


def departing_relation(
    _paradigm: RepositoryParadigm, _gap: ParadigmGap, text: str | None
) -> Repair | None:
    """Drop the retired relation, keeping every other key; an emptied mapping reads `{}`."""
    lines = list((text or "").split("\n"))
    end = _front_matter_end(lines)
    if end is None:
        return None
    start = next(
        (index for index in range(1, end) if re.fullmatch(r"\s*relations:\s*", lines[index])),
        None,
    )
    if start is None:
        return None
    stop = start + 1
    while stop < end and (lines[stop].startswith((" ", "\t")) or not lines[stop].strip()):
        stop += 1
    block = lines[start + 1 : stop]
    retired = next(
        (
            (index, value)
            for index, name, value in _mapping_entries(block)
            if name == "canonical_for"
        ),
        None,
    )
    if retired is None or not retired[1]:
        return None
    kept = block[: retired[0]] + block[_value_end(block, *retired) :]
    while kept and not kept[-1].strip():
        kept.pop()
    # A comment alone parses as null, so an emptied mapping states the empty mapping it means;
    # the comments beside it stay, since a comment is no mapping line.
    replacement = [lines[start], *kept] if _mapping_entries(kept) else ["relations: {}", *kept]
    lines[start:stop] = replacement
    return "\n".join(lines), ""


def _mapping_entries(block: list[str]) -> list[tuple[int, str, str]]:
    """Return the block's own keys as (line, name, value), skipping a block scalar's body.

    A `canonical_for:` inside another key's block scalar is that key's text, not a relation, so
    it is never the retired key and never goes with it.
    """
    entries: list[tuple[int, str, str]] = []
    body = -1
    for index, line in enumerate(block):
        stripped = line.lstrip()
        if not stripped:
            continue
        indent = len(line) - len(stripped)
        if body >= 0 and indent > body:
            continue
        body = -1
        if stripped.startswith("#"):
            continue
        name, separator, value = stripped.partition(":")
        if not separator:
            continue
        value = _unquote(value.strip())
        entries.append((index, name.strip(), value))
        if value in _BLOCK_SCALAR:
            body = indent
    return entries


def _value_end(block: list[str], key: int, value: str) -> int:
    """Return the line after a relation's value; a block scalar's indented body goes with it."""
    if value not in _BLOCK_SCALAR:
        return key + 1
    indent = len(block[key]) - len(block[key].lstrip())
    extent = key + 1
    while extent < len(block) and (
        not block[extent].strip() or len(block[extent]) - len(block[extent].lstrip()) > indent
    ):
        extent += 1
    return extent


def _unquote(value: str) -> str:
    """Return a scalar's value without the quotes that wrapped it."""
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _front_matter_end(lines: list[str]) -> int | None:
    """Return the closing delimiter's line of a leading YAML front matter block."""
    if not lines or lines[0] != "---":
        return None
    return next((index for index in range(1, len(lines)) if lines[index] == "---"), None)
