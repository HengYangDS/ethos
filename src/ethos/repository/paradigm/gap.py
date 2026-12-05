"""The gap record and tracked-carrier reader that every paradigm obligation shares."""

from typing import TYPE_CHECKING
from typing import NamedTuple

from markdown_it import MarkdownIt

if TYPE_CHECKING:
    from pathlib import Path


class ParadigmGap(NamedTuple):
    """One paradigm gap with its carrier, violated obligation and canonical repair."""

    obligation: str
    carrier: str
    repair: str

    @property
    def required_gap(self) -> str:
        """Return the stable gap identity that proof, land and publish report."""
        return f"repository_paradigm_{self.obligation.replace('-', '_')}:{self.carrier}"


def words(text: str) -> str:
    """Compare as words, so a paragraph wrapped across lines equals an unwrapped one."""
    return " ".join(text.split())


def document_opening(text: str) -> str:
    """Return a document's opening, read from its tokens.

    A leading level-one title names the document; the opening is what follows it, up to its first
    section's heading. A document with no heading at all opens at its first block: a paragraph's
    end, or the start of any other block, so text below a list or a fence is outside it. A heading
    inside a fenced block is not a boundary, and text added at the bottom of a long file is never
    part of its opening.
    """
    tokens = MarkdownIt().parse(text)
    lines = text.splitlines()
    start = 0
    if tokens and tokens[0].type == "heading_open" and tokens[0].tag == "h1":
        start = tokens[0].map[1] if tokens[0].map else 0
        tokens = tokens[1:]
        while tokens and tokens[0].type in {"inline", "heading_close"}:
            tokens = tokens[1:]
    for token in tokens:
        if token.type != "heading_open":
            continue
        return "\n".join(lines[start : token.map[0]]) if token.map else ""
    block = next((token for token in tokens if token.map is not None), None)
    if block is None or block.map is None:
        return ""
    stop = block.map[1] if block.type == "paragraph_open" else block.map[0]
    return "\n".join(lines[start:stop])


def tracked_text(root: Path, path: str, tracked: frozenset[str]) -> str | None:
    """Read one tracked carrier as UTF-8 text, or return None when it is absent or unreadable.

    A leading byte-order mark is dropped, so tokens start at the document's first character.
    """
    if path not in tracked:
        return None
    try:
        return (root / path).read_text(encoding="utf-8-sig")
    except OSError, UnicodeError:
        return None
