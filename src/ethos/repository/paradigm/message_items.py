"""The lines of a Git message that a rebuild keeps: all but its declared items."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ethos.repository.paradigm.peer_identity import Feed
    from ethos.repository.paradigm.peer_identity import Sighting

_TRAILER = re.compile(r"([A-Za-z0-9-]+)[ \t]*:[ \t]*(.*)")


def scanned_lines(sighting: Sighting, feed: Feed) -> list[str]:
    """Return the lines the scan reads and a rebuild keeps: all but a message's declared items.

    A removed run takes the blank lines above it when a blank line or the message's end follows. A
    kept line directly below it still needs them: Git reads trailers only after a blank line.
    """
    lines = _marked_lines(sighting, feed)
    kept: list[str] = []
    ended = False
    for before, line in zip(["", *lines], lines, strict=False):
        blank = line is not None and not line.strip()
        if before is None and blank:
            _drop_blank_end(kept)
        ended = line is None or (ended and blank)
        kept += [] if line is None else [line]
    if ended:
        _drop_blank_end(kept)
    return kept


def _marked_lines(sighting: Sighting, feed: Feed) -> list[str | None]:
    """Return a text's lines, with None where a declared trailer or closing paragraph stood."""
    rows = sighting.text.splitlines(keepends=True)
    declared = {trailer for trailer in sighting.trailers if trailer in feed.trailers}
    lines = [None if trailer_line(row) in declared else row for row in rows]
    if sighting.closing and sighting.closing in feed.paragraphs:
        size = len(sighting.closing.splitlines())
        at = _closing_row(rows, size, sighting)
        if at is not None:
            lines[at : at + size] = [None]
    return lines


def trailer_line(line: str) -> str:
    """Return a line as Git prints the trailer that it reads from it, or the line itself."""
    match = _TRAILER.fullmatch(line.rstrip())
    return f"{match.group(1)}: {match.group(2)}" if match else line


def _closing_row(rows: list[str], size: int, sighting: Sighting) -> int | None:
    """Return the row where the closing paragraph starts: the last match above the trailers.

    Its text may also stand below it as a kept trailer. Whole lines are compared, since a kept
    trailer may cite that text inside its own.
    """
    end = len(rows)
    for blank in (True, False) if sighting.trailers else ():
        while end and blank != bool(rows[end - 1].strip()):
            end -= 1
    for at in range(end - size, -1, -1):
        if "".join(rows[at : at + size]).rstrip("\n") == sighting.closing:
            return at
    return None


def _drop_blank_end(lines: list[str]) -> None:
    while lines and not lines[-1].strip():
        lines.pop()
