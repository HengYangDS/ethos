"""Screen output goes through declared presentation modules: raw writes and compact JSON report.

A repository names the exact modules that may write standard output or standard error as
`[screen] modules` in `.ethos/profile.toml`. The language rows declare the forms that write to
each stream and print a compact JSON document on standard output. Comments and string literals are
blanked before a form matches, so an embedded probe script is no gap; a lexed string keeps its
outer quotes, so a blanked string argument still reads as present. Line breaks inside open
parentheses or brackets that no brace block holds are joined, so a call split across lines reads
as one line. A Python brace opens a dict or set literal, so inside an open call its lines join
too. A bracketed group reads five levels deep, so a call nested deeper does not match a form. Both
obligations are reported and block nothing.
"""

import fnmatch
import io
import re
import tokenize
from typing import TYPE_CHECKING

from pygments.lexers import get_lexer_by_name
from pygments.token import Comment
from pygments.token import String

from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import tracked_text
from ethos.repository.profile import load_repository_profile

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import Language
    from ethos.contracts.paradigm.declaration import RepositoryParadigm

SCREEN_OUTPUT = "screen-output"
STRUCTURED_LOGGING = "structured-logging"
_SECTION = "product design contract, Screen Surface"
_LITERAL_TOKENS = frozenset(
    token
    for name in (
        "STRING",
        "COMMENT",
        "FSTRING_START",
        "FSTRING_MIDDLE",
        "FSTRING_END",
        "TSTRING_START",
        "TSTRING_MIDDLE",
        "TSTRING_END",
    )
    if (token := getattr(tokenize, name, None)) is not None
)
_CLOSERS = {"(": ")", "[": "]", "{": "}"}
_JOINED_CLOSERS = frozenset({")", "]"})
_QUOTES = frozenset({'"', "'", "`"})


def screen_output_gaps(
    paradigm: RepositoryParadigm, root: Path, authored: frozenset[str], tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Report declared module entries that name nothing, and writes outside the declared set."""
    profile = load_repository_profile(root)
    if profile.state == "invalid":
        return
    profile_path = paradigm.binding.path("profile")
    modules = profile.declaration.screen.modules if profile.declaration is not None else ()
    for entry in modules:
        if not _covered(entry, tracked):
            yield _entry_gap(entry, profile_path)
    for path in sorted(authored):
        yield from _file_gaps(paradigm, root, path, modules, tracked)


def _file_gaps(
    paradigm: RepositoryParadigm,
    root: Path,
    path: str,
    modules: tuple[str, ...],
    tracked: frozenset[str],
) -> Iterator[ParadigmGap]:
    """Report one file's screen writes and compact JSON outside the declared modules."""
    profile_path = paradigm.binding.path("profile")
    language = paradigm.language_of(path)
    if language is None or not _declares_screen(language) or _is_test(language, path):
        return
    text = tracked_text(root, path, tracked)
    if text is None:
        return
    blanked = _blanked(text, language)
    declared = any(_covers(entry, path) for entry in modules)
    compact = _matches(language.compact_json, blanked)
    if compact or (not declared and _matches(language.screen_stdout, blanked)):
        yield _screen_gap(path, profile_path)
    if not declared and _matches(language.screen_stderr, blanked):
        yield _log_gap(path, profile_path)


def _declares_screen(language: Language) -> bool:
    """Whether the language row declares any screen form."""
    return bool(language.screen_stdout or language.screen_stderr or language.compact_json)


def _is_test(language: Language, path: str) -> bool:
    """Whether the language's own test convention names the path."""
    name = path.rpartition("/")[2]
    return any(fnmatch.fnmatchcase(name, pattern) for pattern in language.tests)


def _covered(entry: str, tracked: frozenset[str]) -> bool:
    """Whether a declared module entry names a tracked path or a directory that holds one."""
    if entry.endswith("/"):
        return any(path.startswith(entry) for path in tracked)
    return entry in tracked


def _covers(entry: str, path: str) -> bool:
    """Whether a declared module entry covers one path: exact path, or the files below a root."""
    return path.startswith(entry) if entry.endswith("/") else path == entry


def _matches(forms: tuple[str, ...], text: str) -> bool:
    """Whether any declared form matches one line of the blanked text."""
    return any(re.search(form, line) for form in forms for line in text.splitlines())


def _blanked(text: str, language: Language) -> str:
    """Return the text with comments and string contents blanked and open-bracket lines joined."""
    if language.measure == "python-syntax":
        return _joined(_blanked_python(text), brace_literals=True)
    return _joined(_blanked_lexed(text, language.lexer))


def _joined(text: str, *, brace_literals: bool = False) -> str:
    """Replace line breaks with spaces while the innermost open bracket is `(` or `[`.

    A brace block keeps its lines apart, even inside an open parenthesis: in Go, Rust and
    JavaScript it opens a body, and joining a body would let a lookahead read a later statement's
    arguments. A Python brace opens a dict or set literal, so inside an open parenthesis or
    bracket its lines join as well.
    """
    chars = list(text)
    stack: list[str] = []
    for index, char in enumerate(chars):
        if char in _CLOSERS:
            stack.append(_CLOSERS[char])
        elif stack and char == stack[-1]:
            stack.pop()
        elif stack and _joins(stack, brace_literals=brace_literals) and char in "\r\n":
            chars[index] = " "
    return "".join(chars)


def _joins(stack: list[str], *, brace_literals: bool) -> bool:
    """Whether a line break inside the innermost open bracket is replaced with a space."""
    if stack[-1] in _JOINED_CLOSERS:
        return True
    return (
        brace_literals
        and stack[-1] == "}"
        and any(closer in _JOINED_CLOSERS for closer in stack[:-1])
    )


def _blank_spans(text: str, spans: list[tuple[int, int]]) -> str:
    """Replace each character offset span with spaces, keeping every line break."""
    chars = list(text)
    for start, end in spans:
        for index in range(start, end):
            if chars[index] not in "\r\n":
                chars[index] = " "
    return "".join(chars)


def _blanked_python(text: str) -> str:
    """Blank Python comments and string literal tokens; invalid syntax is read unblanked."""
    offsets = [0]
    for line in io.StringIO(text).readlines():
        offsets.append(offsets[-1] + len(line))

    def offset(position: tuple[int, int]) -> int:
        row, column = position
        return offsets[row - 1] + column if row - 1 < len(offsets) else offsets[-1]

    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except tokenize.TokenError, IndentationError:
        return text
    spans = [
        (offset(token.start), offset(token.end))
        for token in tokens
        if token.type in _LITERAL_TOKENS
    ]
    blanked = _blank_spans(text, spans)
    return blanked.replace("\\\r\n", "   ").replace("\\\n", "  ")


def _blanked_lexed(text: str, lexer: str) -> str:
    """Blank the tokens a language's Pygments lexer types as a comment or a string.

    A string token keeps its outer quote characters, so a blanked string argument still reads as
    present; the characters between them are blanked. A comment is blanked whole.
    """
    spans: list[tuple[int, int]] = []
    position = 0
    for token, value in get_lexer_by_name(lexer, stripnl=False, ensurenl=False).get_tokens(text):
        end = position + len(value)
        if value and (token in Comment or token in String or token in String.Doc):
            start, stop = position, end
            if token not in Comment:
                start += text[position] in _QUOTES
                stop -= text[end - 1] in _QUOTES
            spans.append((start, stop))
        position = end
    return _blank_spans(text, spans)


def _entry_gap(entry: str, profile_path: str) -> ParadigmGap:
    """State that a declared screen module names no tracked path."""
    return ParadigmGap(
        SCREEN_OUTPUT,
        profile_path,
        f"{profile_path} names [screen].modules entry {entry!r} that matches no tracked path: "
        f"remove it or name the module that writes the screen ({_SECTION})",
    )


def _screen_gap(path: str, profile_path: str) -> ParadigmGap:
    """State how to render one file's standard output through a presentation module."""
    return ParadigmGap(
        SCREEN_OUTPUT,
        path,
        f"render {path}'s screen output through a presentation module declared under "
        f"[screen].modules in {profile_path} as a 2-space indented JSON document headed by "
        "schema_version and its outcome, or a human frame with state, reasons and next "
        f"({_SECTION}; reference aigw-cli internal/terminal)",
    )


def _log_gap(path: str, profile_path: str) -> ParadigmGap:
    """State how to send one file's diagnostics through the structured logger."""
    return ParadigmGap(
        STRUCTURED_LOGGING,
        path,
        f"send {path}'s diagnostics through the language's structured logger to stderr, "
        "configured once in the presentation module, or declare the module that writes the "
        f"screen under [screen].modules in {profile_path} ({_SECTION})",
    )
