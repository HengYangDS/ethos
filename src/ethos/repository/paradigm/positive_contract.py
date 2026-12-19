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
    tests = {path: language for path in tracked if (language := _test_language(paradigm, path))}
    held: str | None = None
    for path in sorted(set(tests) & authored):
        denials = _denials(tests[path], tracked_text(root, path, tracked) or "")
        if not denials:
            continue
        if held is None:
            history = _history(paradigm, root)
            held = "\n".join(
                tracked_text(root, other, tracked) or ""
                for other in sorted(tracked)
                if other not in tests and not history(other)
            )
        retired = [(line, value) for line, value in denials if value not in held]
        if retired:
            named = "; ".join(f"line {line} denies {value!r}" for line, value in retired)
            yield ParadigmGap(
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
    return [
        (number, value)
        for number, value in found
        if not any(value in line for other, line in enumerate(lines, 1) if other not in denied)
    ]


def _history(paradigm: RepositoryParadigm, root: Path) -> Callable[[str], bool]:
    """Return whether a path is history: a record, a retained root, the changelog or a decision."""
    profile = load_repository_profile(root)
    roots = (
        paradigm.immutable_roots if profile.state == "invalid" else effective_record_roots(profile)
    )
    prefixes = (*roots, *paradigm.retained_roots)
    decision = re.compile(paradigm.documents.decision_record_name)
    return lambda path: (
        path.startswith(prefixes)
        or path == paradigm.release.changelog
        or decision.match(path.rpartition("/")[2]) is not None
    )
