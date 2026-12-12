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
    from collections.abc import Callable
    from collections.abc import Iterable
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import Language
    from ethos.contracts.paradigm.declaration import RepositoryParadigm


class MeasureDeclarationError(ValueError):
    """A `Language` declares a measure that cannot be applied.

    Its name is not in `MEASURES`, or it names a lexer Pygments cannot load. The file is readable
    and the fault is the declaration's, so the message is written as the repair `code_size_gaps`
    reports; the generic `ValueError` gap tells the reader to make a file readable, which a
    readable file cannot act on (reviews of 4bd4d1d34..c198230e0 and c198230e0..df7a80cae).
    `Language.measure` is a validated literal and the contract tests load every declared lexer, so
    only `model_copy(update=...)` or a Pygments that drops a lexer reaches it.
    """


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
        except MeasureDeclarationError as error:
            gaps.append(ParadigmGap("code-size", path, str(error)))
            continue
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
    read is still a gap, so this raises what `effective_lines` would raise. Both read one table,
    `MEASURES`, so a measure added there is checked and counted alike. A lexer measure refuses
    only a lexer it cannot load, which is the declaration's fault: probed on 2026-12-12 with the
    pinned Pygments, none of the thirteen lexers the paradigm declares raises on an unterminated
    string, comment, tag or control bytes (52 cases), so a lexer source itself has no unreadable
    state.
    """
    _measure(language)[0](language, source)


def effective_lines(language: Language, source: str) -> int:
    """Return one source text's effective lines under its language's measure.

    Source that the measure cannot read raises the measure's `SyntaxError` or `ValueError`.
    """
    return _measure(language)[1](language, source)


def _measure(
    language: Language,
) -> tuple[Callable[[Language, str], object], Callable[[Language, str], int]]:
    """The check and count of one language's measure; an undeclared name is a declaration gap.

    A bare `KeyError` from the table would escape `code_size_gaps` and abort the whole report for
    one bad declaration (review of bc1463227..cba7b2461).
    """
    try:
        return MEASURES[language.measure]
    except KeyError:
        valid = ", ".join(sorted(MEASURES))
        message = (
            f"declare {language.id}'s measure as one of {valid} in the paradigm's declaration, "
            f"in place of {language.measure!r}"
        )
        raise MeasureDeclarationError(message) from None


# Each measure the declaration admits (`Language.measure`), as (check, count): the check raises
# exactly what the count would raise on unreadable source, at a fraction of its cost.
MEASURES: dict[str, tuple[Callable[[Language, str], object], Callable[[Language, str], int]]] = {
    "python-syntax": (
        lambda _language, source: ast.parse(source),
        lambda _language, source: effective_code_lines_for_source(source),
    ),
    "lexer": (
        lambda language, _source: _declared_lexer(language),
        lambda language, source: lexed_effective_lines(source, _declared_lexer(language)),
    ),
}


def _declared_lexer(language: Language) -> str:
    """Return the language's lexer name, refusing one Pygments cannot load as a declaration gap.

    `require_lexer` does nothing but load the lexer, so its only `ValueError` is Pygments'
    `ClassNotFound`; catching it here keeps this module free of a Pygments import.
    """
    try:
        require_lexer(language.lexer)
    except ValueError:
        message = (
            f"declare a lexer the locked Pygments provides for {language.id} in the paradigm's "
            f"declaration, in place of {language.lexer!r}"
        )
        raise MeasureDeclarationError(message) from None
    return language.lexer
