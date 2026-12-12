"""Deterministic repairs of a page's front matter and its departing vocabulary.

The repairs here edit one leading YAML block line by line: the state, its visible `Status:`
claim, and the retired `canonical_for` relation. Everything below the block stays as written.
"""

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ethos.contracts.paradigm.declaration import RepositoryParadigm
    from ethos.repository.paradigm.gap import ParadigmGap
    from ethos.repository.paradigm.gap import Repair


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
        target = paradigm.documents.departing_target(value.strip())
        if target is not None:
            lines[index] = f"state: {target}"
            break
    else:
        return None
    for index in range(end + 1, len(lines)):
        line = lines[index]
        stripped = line.lstrip()
        if not stripped.startswith("Status:"):
            continue
        indent = line[: len(line) - len(stripped)]
        word, _, tail = stripped.removeprefix("Status:").strip().partition(" ")
        bare = word.rstrip(".;,")
        target = paradigm.documents.departing_target(bare)
        if target is None:
            continue
        lines[index] = f"{indent}Status: {target}{word[len(bare) :]}{f' {tail}' if tail else ''}"
    return "\n".join(lines), ""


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
        (index for index, line in enumerate(block) if re.match(r"\s+canonical_for:", line)), None
    )
    if retired is None or not _scalar_value(block[retired]):
        return None
    kept = block[:retired] + block[_value_end(block, retired) :]
    while kept and not kept[-1].strip():
        kept.pop()
    replacement = [lines[start], *kept] if any(line.strip() for line in kept) else ["relations: {}"]
    lines[start:stop] = replacement
    return "\n".join(lines), ""


_BLOCK_SCALAR = frozenset({"|", ">", "|-", ">-", "|+", ">+"})


def _scalar_value(line: str) -> str:
    """Return the retired key's own value on its line."""
    return line.partition("canonical_for:")[2].strip()


def _value_end(block: list[str], key: int) -> int:
    """Return the line after a relation's value; a block scalar's indented body goes with it."""
    if _scalar_value(block[key]) not in _BLOCK_SCALAR:
        return key + 1
    indent = len(block[key]) - len(block[key].lstrip())
    extent = key + 1
    while extent < len(block) and (
        not block[extent].strip() or len(block[extent]) - len(block[extent].lstrip()) > indent
    ):
        extent += 1
    return extent


def _front_matter_end(lines: list[str]) -> int | None:
    """Return the closing delimiter's line of a leading YAML front matter block."""
    if not lines or lines[0] != "---":
        return None
    return next((index for index in range(1, len(lines)) if lines[index] == "---"), None)
