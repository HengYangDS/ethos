"""The per-file code ceiling's measure of a file of a registered language.

The paradigm report applies it to every authored file and `pre-commit` to every staged one.

The ceiling itself is the `size` group's declared parameter, which a repository binding may set
by the rule in `ethos.repository.paradigm.parameters`.
"""

import ast
from typing import TYPE_CHECKING

from ethos.measure import effective_code_lines_for_source
from ethos.measure import lexed_effective_lines
from ethos.measure import require_lexer
from ethos.repository.paradigm.gap import ParadigmGap

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import Language
    from ethos.contracts.paradigm.declaration import RepositoryParadigm


def code_size_gaps(
    paradigm: RepositoryParadigm,
    root: Path,
    authored_paths: Iterable[str],
    ceiling: int,
) -> tuple[ParadigmGap, ...]:
    """Measure every authored file of a registered language against the code ceiling."""
    gaps: list[ParadigmGap] = []
    for path in sorted(set(authored_paths)):
        language = paradigm.language_of(path)
        carrier = root / path
        if language is None or not carrier.is_file():
            continue
        unreadable = f"make {path} readable UTF-8 {language.id} source so it can be measured"
        try:
            source = carrier.read_text(encoding="utf-8")
            # `read_text` opens in universal-newlines mode, so `source` holds "\n" for every
            # terminator the file used and this is the physical line count: each "\n" closes a
            # line, and a non-empty source that ends without one has a last line. Splitting on
            # every terminator Python knows would overcount a form-feed-separated file into the
            # full measure, against the point of this short-circuit.
            if source.count("\n") + bool(source) - source.endswith("\n") <= ceiling:
                _check_readable(language, source)
                continue
            effective = effective_lines(language, source)
        except OSError, UnicodeError, SyntaxError, ValueError:
            gaps.append(ParadigmGap("code-size", path, unreadable))
            continue
        if effective > ceiling:
            repair = (
                f"split {path} by semantic ownership into a subdirectory of modules, "
                f"each at most {ceiling} effective lines"
            )
            gaps.append(ParadigmGap("code-size", path, repair))
    return tuple(gaps)


def _check_readable(language: Language, source: str) -> None:
    """Refuse what the measure could not read, without counting effective lines.

    A source whose physical lines fit the ceiling cannot exceed it, but one the measure cannot
    read is still a gap, so this raises what `effective_lines` would raise, on the same dispatch.
    A lexer measure refuses only a lexer it cannot load: probed on 2026-12-12 with the pinned
    Pygments, none of the thirteen lexers the paradigm declares raises on an unterminated string,
    comment, tag or control bytes (52 cases), so a lexer source itself has no unreadable state
    (reviews of 76f70129e..dd24a74df, comment 2, and 1ad50551d..08cb37306, comments 1 and 3).
    """
    if language.measure == "lexer":
        require_lexer(language.lexer)
        return
    ast.parse(source)


def effective_lines(language: Language, source: str) -> int:
    """Return one source text's effective lines under its language's measure.

    Source that the measure cannot read raises the measure's `SyntaxError` or `ValueError`.
    `_check_readable` follows this dispatch; change both together.
    """
    if language.measure == "lexer":
        return lexed_effective_lines(source, language.lexer)
    return effective_code_lines_for_source(source)
