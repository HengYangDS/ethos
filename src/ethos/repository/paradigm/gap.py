"""The gap record and tracked-carrier reader that every paradigm obligation shares."""

import tomllib
from pathlib import PurePosixPath
from typing import TYPE_CHECKING
from typing import Any
from typing import NamedTuple

from markdown_it import MarkdownIt

from ethos.repository.policy.references.markdown import markdown_tokens

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from markdown_it.token import Token

    from ethos.contracts.paradigm.declaration import RepositoryParadigm


class ParadigmGap(NamedTuple):
    """One paradigm gap with its carrier, violated obligation and canonical repair."""

    obligation: str
    carrier: str
    repair: str

    @property
    def required_gap(self) -> str:
        """Return the stable gap identity that proof, land and publish report."""
        return f"repository_paradigm_{self.obligation.replace('-', '_')}:{self.carrier}"


# The repaired text, or None when the repair removes the carrier, and a follow-up command.
type Repair = tuple[str | None, str]
type Handler = Callable[[RepositoryParadigm, ParadigmGap, str | None], Repair | None]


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
    start, tokens = _after_title(MarkdownIt().parse(text))
    stop = _opening_end(tokens)
    return "" if stop is None else "\n".join(text.splitlines()[start:stop])


def _after_title(tokens: list[Token]) -> tuple[int, list[Token]]:
    """Skip a leading level-one title: return the line after it and the tokens that follow."""
    if not tokens or tokens[0].type != "heading_open" or tokens[0].tag != "h1":
        return 0, tokens
    start = tokens[0].map[1] if tokens[0].map else 0
    rest = tokens[1:]
    while rest and rest[0].type in {"inline", "heading_close"}:
        rest = rest[1:]
    return start, rest


def _opening_end(tokens: list[Token]) -> int | None:
    """Return the line the opening stops at: the first heading, else the first block's bound."""
    heading = next((token for token in tokens if token.type == "heading_open"), None)
    if heading is not None:
        return heading.map[0] if heading.map else None
    block = next((token for token in tokens if token.map is not None), None)
    if block is None or block.map is None:
        return None
    return block.map[1] if block.type == "paragraph_open" else block.map[0]


def code_block_lines(text: str) -> set[int]:
    """Return the line indexes a text's fenced and indented code blocks hold.

    Such a block is an example that quotes the vocabulary; it is the page's text, not its claim.
    """
    return {
        line
        for block in markdown_tokens(text) or ()
        if block.type in {"fence", "code_block"} and block.map
        for line in range(*block.map)
    }


BYTE_ORDER_MARK = "\ufeff"


def without_mark(text: str | None) -> str | None:
    """Return the text a handler edits: with a leading byte-order mark dropped."""
    return None if text is None else text.removeprefix(BYTE_ORDER_MARK)


def with_mark(text: str | None, original: str | None) -> str | None:
    """Return a handler's mark-free edit as its carrier writes it, with the original text's mark."""
    if text is not None and original is not None and original.startswith(BYTE_ORDER_MARK):
        return BYTE_ORDER_MARK + text
    return text


def tracked_text(root: Path, path: str, tracked: frozenset[str]) -> str | None:
    """Read one tracked carrier as UTF-8 text, or return None when it is absent or unreadable.

    Only a regular file is read, since another kind, such as a pipe, may never end. A leading
    byte-order mark is dropped, so tokens start at the document's first character.
    """
    carrier = root / path
    if path not in tracked or not carrier.is_file():
        return None
    try:
        return carrier.read_text(encoding="utf-8-sig")
    except OSError, UnicodeError:
        return None


def linked(root: Path, path: str) -> bool:
    """Whether a link leads to a repository path; Git tracks a link, not the text it leads to."""
    parts = PurePosixPath(path).parts
    return any(root.joinpath(*parts[:depth]).is_symlink() for depth in range(1, len(parts) + 1))


def carrier_text(root: Path, path: str) -> str | None:
    """Read a carrier's working text as UTF-8, a byte-order mark kept, or None when it is absent.

    Only a regular file that no link leads to is read: Git tracks a link, not the text it leads to,
    and another kind of file may never end. Either raises, so its gap stays reported.
    """
    carrier = root / path
    if linked(root, path) or (carrier.exists() and not carrier.is_file()):
        raise OSError(path)
    try:
        return carrier.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None


def toml_document(text: str | None) -> dict[str, Any] | None:
    """Parse a TOML carrier's text: absent text is an empty document, and None did not parse.

    A caller that reads no declaration from an unreadable carrier writes `or {}`; one that names
    the carrier as unread keeps the None.
    """
    try:
        return tomllib.loads(text or "")
    except tomllib.TOMLDecodeError:
        return None
