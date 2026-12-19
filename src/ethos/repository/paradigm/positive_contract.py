"""Tests state positive contracts: a negated assertion names no value that only history holds.

A test that asserts one old name absent is a reverse patch. Its value lives nowhere else: not on
another line of its file and not in a tracked file outside the tests and the history. A value that
the product still states, or that the test itself writes and then checks, is a positive check and
no gap. The language rows declare the test files and the negation forms; the gap is reported, so
the authors restate the test, and nothing blocks.
"""

import fnmatch
import re
from typing import TYPE_CHECKING

from ethos.contracts.paradigm.declaration import literal_value
from ethos.contracts.paradigm.declaration import negation_pattern
from ethos.repository.paradigm.gap import ParadigmGap
from ethos.repository.paradigm.gap import tracked_text
from ethos.repository.profile import effective_record_roots
from ethos.repository.profile import load_repository_profile

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Iterator
    from pathlib import Path

    from ethos.contracts.paradigm.declaration import Language
    from ethos.contracts.paradigm.declaration import RepositoryParadigm

POSITIVE_CONTRACT = "positive-contract"
# A value names something when it has three characters and a letter; `--` or `1.0` names nothing.
_NAMING = re.compile(r"(?=.{3})[^A-Za-z]*[A-Za-z]")


def positive_contract_gaps(
    paradigm: RepositoryParadigm, root: Path, authored: frozenset[str], tracked: frozenset[str]
) -> Iterator[ParadigmGap]:
    """Report each authored test file whose negated assertion names a value held only in history."""
    tests = _test_files(paradigm, tracked)
    denials = _file_denials(root, tracked, tests, authored)
    # A denied value is retired unless a product file, read one at a time, still holds it.
    pending = _still_held(denials, paradigm, root, tests, tracked)
    for path, found in denials.items():
        retired = [(line, value) for line, value in found if value in pending]
        if retired:
            yield _gap(path, retired)


def _test_files(paradigm: RepositoryParadigm, tracked: frozenset[str]) -> dict[str, Language]:
    """Return each tracked test file with the language whose test convention names it."""
    files: dict[str, Language] = {}
    for path in tracked:
        language = _test_language(paradigm, path)
        if language is not None:
            files[path] = language
    return files


def _file_denials(
    root: Path, tracked: frozenset[str], tests: dict[str, Language], authored: frozenset[str]
) -> dict[str, list[tuple[int, str]]]:
    """Return each authored test file's denied values, the lines that deny them excluded."""
    return {
        path: _denials(tests[path], tracked_text(root, path, tracked) or "")
        for path in sorted(set(tests) & authored)
    }


def _still_held(
    denials: dict[str, list[tuple[int, str]]],
    paradigm: RepositoryParadigm,
    root: Path,
    tests: dict[str, Language],
    tracked: frozenset[str],
) -> set[str]:
    """Return each denied value that no read product file still mentions."""
    pending = {value for found in denials.values() for _, value in found}
    history = _history(paradigm, root) if pending else None
    if pending and history is not None:
        for other in sorted(tracked):
            if not pending:
                break
            if other in tests or history(other):
                continue
            pending = _without_mentions(pending, tracked_text(root, other, tracked))
    return pending


def _without_mentions(pending: set[str], text: str | None) -> set[str]:
    """Drop the values text mentions as whole tokens."""
    if not text:
        return pending
    return pending - {value for value in pending if _mentions(value, text)}


def _gap(path: str, retired: list[tuple[int, str]]) -> ParadigmGap:
    """State how to restate one test file's retired denials as positive contracts."""
    named = "; ".join(f"line {line} denies {value!r}" for line, value in retired)
    return ParadigmGap(
        POSITIVE_CONTRACT,
        path,
        f"restate {path} as positive contracts ({named}): assert the complete accepted set "
        "by equality, or declare a refused input where the product reads it and assert "
        "over that set (product design contract, Construction And Evolution Discipline)",
    )


def _test_language(paradigm: RepositoryParadigm, path: str) -> Language | None:
    """Return the language whose own test convention names the path."""
    name = path.rpartition("/")[2]
    return next(
        (
            language
            for language in paradigm.language
            if name.endswith(language.suffixes)
            and any(fnmatch.fnmatchcase(name, pattern) for pattern in language.tests)
        ),
        None,
    )


def _denials(language: Language, text: str) -> list[tuple[int, str]]:
    """Return each denied value with its line, when no other line of the file holds it."""
    lines = text.splitlines()
    found = [
        (number, value)
        for number, line in enumerate(lines, 1)
        for form in language.negations
        if (pattern := negation_pattern(form))
        for match in pattern.finditer(line)
        if _NAMING.match(value := literal_value(match["string"]))
    ]
    denied = {number for number, _ in found}
    rest = "\n".join(line for other, line in enumerate(lines, 1) if other not in denied)
    return [(number, value) for number, value in found if not _mentions(value, rest)]


def _mentions(value: str, text: str) -> bool:
    """Whether text holds value as a whole token, not part or the prefix of a longer name.

    A longer hyphenated, dotted or slashed name does not hold a shorter value, whether the
    shorter value is the prefix or the suffix: `--offline-mode` holds neither `--offline` nor
    `offline-mode`, and `com.example.old.flag` does not hold `old.flag`.
    """
    return (
        re.search(
            rf"(?<![A-Za-z0-9_./-]){re.escape(value)}(?![A-Za-z0-9_])(?![./-]+[A-Za-z0-9_])",
            text,
        )
        is not None
    )


def _history(paradigm: RepositoryParadigm, root: Path) -> Callable[[str], bool] | None:
    """Return whether a path is history: a record, a retained root, the changelog or a decision.

    An invalid profile leaves the record roots its declaration names unknown; the held corpus is
    then not read, and every denied value is reported rather than read as still held.
    """
    profile = load_repository_profile(root)
    if profile.state == "invalid":
        return None
    prefixes = (*effective_record_roots(profile), *paradigm.retained_roots)
    decision = re.compile(paradigm.documents.decision_record_name)
    return lambda path: (
        path.startswith(prefixes)
        or path == paradigm.release.changelog
        or decision.match(path.rpartition("/")[2]) is not None
    )
