"""The code ceiling decides from physical lines before it measures effective lines."""

from typing import TYPE_CHECKING
from typing import get_args

import pytest

import ethos.repository.paradigm.size as size_module
from ethos.contracts.paradigm.declaration import Language
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.report import repository_paradigm_report
from ethos.repository.paradigm.size import code_size_gaps
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import conforming_checkout
from tests.support.paradigm import paradigm_report
from tests.support.paradigm import python_lines

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

_CEILING = load_repository_paradigm().parameter_defaults("size")["code_effective_lines"]
_MODULE = "src/sample/module.py"
_GO = "cmd/sample/sized.go"
_GAP = "repository_paradigm_code_size:"


def test_a_file_under_the_ceiling_in_physical_lines_is_not_measured(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The shortcut's whole effect is work avoided, which no outcome can show.

    A file whose physical lines fit cannot exceed the ceiling, so measuring it is wasted work; the
    report it produces is the same either way. The measure is patched to make the "not called" fact
    observable, and this is the only test that observes the shortcut at all: without it, deleting
    the early return in `code_size_gaps` leaves every other test green while the 1.6-1.8 s cost
    this Change removed comes back (review of bd111931d..beaf9bd08, comments 3 and 5).
    """
    files = {**CONFORMING, _MODULE: python_lines(_CEILING - 1)}
    paradigm_report(tmp_path, files)
    measured: list[str] = []

    def record(_language: object, text: str) -> int:
        measured.append(text)
        message = "a file under the ceiling must not be measured"
        raise AssertionError(message)

    monkeypatch.setattr(size_module, "effective_lines", record)
    gaps = code_size_gaps(load_repository_paradigm(), tmp_path, tuple(files), _CEILING)
    assert gaps == ()
    assert measured == []


def test_a_file_over_the_ceiling_in_physical_lines_is_still_measured(tmp_path: Path) -> None:
    """The shortcut decides only files it can decide; the measurement keeps deciding the rest.

    The source is longer than the ceiling in physical lines and exactly at it in effective lines, so
    a reader that trusted the physical count alone would report a gap and the measurement does not.
    """
    source = '"""' + "documentation\n" * 600 + '"""\n' + python_lines(_CEILING)
    assert paradigm_report(tmp_path, {**CONFORMING, _MODULE: source})["required_gaps"] == []
    over = {**CONFORMING, _MODULE: source + python_lines(1)}
    assert paradigm_report(tmp_path, over)["required_gaps"] == [f"{_GAP}{_MODULE}"]


def test_a_cr_only_source_over_the_ceiling_is_measured(tmp_path: Path) -> None:
    r"""The count's safety rests on the read translating terminators; this pins that dependency.

    `code_size_gaps` reads through `Path.read_text`, which opens in universal-newlines mode, so a
    source written with CR-only terminators reaches the count as "\n"-terminated text and is
    measured. Replacing that read with bytes, or opening with newline="", would let such a file
    hold `_CEILING + 1` effective lines and pass the ceiling unmeasured; this case fails then.
    """
    source = python_lines(_CEILING + 1).replace("\n", "\r")
    report = paradigm_report(tmp_path, {**CONFORMING, _MODULE: source})
    assert report["required_gaps"] == [f"{_GAP}{_MODULE}"]


def test_a_last_line_without_a_newline_counts_as_a_line(tmp_path: Path) -> None:
    """A source over the ceiling whose last line has no terminator is still measured.

    Counting terminators alone would read `_CEILING + 1` lines as `_CEILING` and skip the measure
    (independent review of b0a735de6..27add0225, F5).
    """
    source = python_lines(_CEILING + 1).removesuffix("\n")
    report = paradigm_report(tmp_path, {**CONFORMING, _MODULE: source})
    assert report["required_gaps"] == [f"{_GAP}{_MODULE}"]


def test_an_unparsable_source_is_reported_at_any_size(tmp_path: Path) -> None:
    """A source without a measurement is a gap whatever its size, as before the short-circuit."""
    report = paradigm_report(tmp_path, {**CONFORMING, _MODULE: "def invalid(\n"})
    assert report["required_gaps"] == [f"{_GAP}{_MODULE}"]


def test_an_undecodable_source_is_reported_at_any_size(tmp_path: Path) -> None:
    """Bytes that are not UTF-8 stay a gap at a size the short-circuit would otherwise skip."""
    files = {**CONFORMING, _MODULE: "value = 1\n"}
    paradigm_report(tmp_path, files)
    (tmp_path / _MODULE).write_bytes(b"name = '\xff'\n")
    report = repository_paradigm_report(
        tmp_path, tracked_paths=tuple(files), line_endings=conforming_checkout(tuple(files))
    )
    assert report["required_gaps"] == [f"{_GAP}{_MODULE}"]


def test_a_lexer_file_under_the_ceiling_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A lexer language whose physical lines fit the ceiling is not measured and passes.

    The empty gap list alone would also hold for a file that was measured and fits, so the lexer's
    measure is made to record its calls: no call is the shortcut's whole effect (review finding 2
    of the independent reader, 2026-12-12).
    """
    under = "".join(f"var v{index} = {index}\n" for index in range(_CEILING - 1))
    measured: list[str] = []

    def record(source: str, _lexer: str) -> int:
        measured.append(source)
        message = "a lexer file under the ceiling must not be measured"
        raise AssertionError(message)

    monkeypatch.setattr(size_module, "lexed_effective_lines", record)
    assert paradigm_report(tmp_path, {**CONFORMING, _GO: under})["required_gaps"] == []
    assert measured == []


def test_an_undeclared_measure_is_a_gap_that_names_the_declaration(tmp_path: Path) -> None:
    """A measure name outside the table is a gap whose repair is the declaration, not the file.

    `Language.measure` is a validated literal, but `model_copy(update=...)` reaches past it, so an
    undeclared name is reachable; `code_size_gaps` turns `ValueError` into a readability gap, whose
    repair asks for a file that is already readable and so is never carried out, so the detail
    needs its own exception (reviews of bc1463227..cba7b2461 and 4bd4d1d34..c198230e0). The source
    is valid Python, so a lost `model_copy` update gives no gap at all and this stays on the
    `_measure` path.
    """
    paradigm = load_repository_paradigm()
    unknown = Language(id="go", suffixes=(".go",), measure="python-syntax")
    broken = unknown.model_copy(update={"measure": "no-such-measure"})
    declared = paradigm.model_copy(update={"language": (broken,)})
    (tmp_path / _GO).parent.mkdir(parents=True)
    (tmp_path / _GO).write_text(python_lines(1), encoding="utf-8")
    (gap,) = code_size_gaps(declared, tmp_path, (_GO,), _CEILING)
    assert gap.carrier == _GO
    assert "readable" not in gap.repair
    assert "'no-such-measure'" in gap.repair
    assert "python-syntax" in gap.repair


def test_unreadable_source_keeps_the_readable_repair(tmp_path: Path) -> None:
    """The declaration repair is for an undeclared measure only; unreadable source keeps its own.

    A wrong declaration must not read as an unreadable file, and an unreadable file must not read
    as a wrong declaration.
    """
    (tmp_path / _MODULE).parent.mkdir(parents=True)
    (tmp_path / _MODULE).write_text("def invalid(\n", encoding="utf-8")
    (gap,) = code_size_gaps(load_repository_paradigm(), tmp_path, (_MODULE,), _CEILING)
    expected = f"make {_MODULE} readable UTF-8 python source so it can be measured"
    assert gap.repair == expected


def test_a_lexer_the_measure_cannot_load_is_a_declaration_gap_at_any_size(tmp_path: Path) -> None:
    """A lexer name Pygments cannot load is the declaration's fault, under the ceiling and over it.

    The file is readable, so the repair names the declaration: the check and the count both refuse
    the lexer the same way (review of c198230e0..df7a80cae).
    """
    paradigm = load_repository_paradigm()
    unknown = Language(id="go", suffixes=(".go",), measure="lexer", lexer="no-such-lexer")
    unloadable = paradigm.model_copy(update={"language": (unknown,)})
    over = "cmd/sample/over.go"
    (tmp_path / _GO).parent.mkdir(parents=True)
    (tmp_path / _GO).write_text("var v = 1\n", encoding="utf-8")
    (tmp_path / over).write_text("var v = 1\n" * (_CEILING + 1), encoding="utf-8")
    gaps = code_size_gaps(unloadable, tmp_path, (_GO, over), _CEILING)
    assert [gap.carrier for gap in gaps] == sorted((_GO, over))
    for gap in gaps:
        assert "readable" not in gap.repair
        assert "'no-such-lexer'" in gap.repair


def test_a_lexer_file_over_the_ceiling_is_reported(tmp_path: Path) -> None:
    """A lexer language above the ceiling keeps the measure it had before the short-circuit."""
    over = "".join(f"var v{index} = {index}\n" for index in range(_CEILING + 1))
    report = paradigm_report(tmp_path, {**CONFORMING, _GO: over})
    assert report["required_gaps"] == [f"{_GAP}{_GO}"]


def test_every_declared_measure_is_checked_and_counted() -> None:
    """The readability check and the count read one table that covers every declared measure."""
    declared = set(get_args(Language.model_fields["measure"].annotation))
    assert set(size_module.MEASURES) == declared


# Sources the check and the count must refuse alike: valid code, a syntax error, an unterminated
# string, a null byte, a form feed between statements, and a string expression that shares a line
# with a statement after an indented block, which the count once refused while `ast.parse` took it
# (independent review of b0a735de6..27add0225, F4).
_READINGS = (
    "x = 1\n",
    "def broken(:\n",
    '"""unterminated\n',
    "x = 1\x00\n",
    'x = 1\f\n"""doc"""\ny = 2\n',
    'if x:\n        a = 1\n"doc"; b = 2\n',
)


def _refusal(measure: Callable[[Language, str], object], language: Language, source: str) -> str:
    """The class of what `code_size_gaps` reads as unreadable; any other exception fails."""
    try:
        measure(language, source)
    except (OSError, UnicodeError, SyntaxError, ValueError) as error:
        return type(error).__name__
    return ""


@pytest.mark.parametrize("measure", sorted(size_module.MEASURES))
@pytest.mark.parametrize("source", _READINGS)
def test_each_measure_checks_what_its_count_refuses(measure: str, source: str) -> None:
    """Under the ceiling only the check runs, so it refuses exactly what the count would refuse.

    Otherwise the verdict on one file would depend on its size (review of b0a735de6..27add0225,
    comment 3). Each declared measure is held to it, so a measure added later is too. The lexer
    measure's check reads no source: these readings hold it only as far as no declared lexer raises
    on content, the probe `_check_readable` records (review of b3e574907..703ab0aa2, comment 5).
    """
    languages = load_repository_paradigm().language
    language = next((item for item in languages if item.measure == measure), None)
    assert language is not None, f"no declared language uses the measure {measure!r}"
    check, count = size_module.MEASURES[measure]
    assert _refusal(check, language, source) == _refusal(count, language, source)
