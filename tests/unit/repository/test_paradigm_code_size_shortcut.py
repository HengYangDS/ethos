"""The code ceiling decides from physical lines before it measures effective lines."""

from typing import TYPE_CHECKING

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.report import repository_paradigm_report
from tests.support.paradigm import (
    CONFORMING,
    conforming_checkout,
    paradigm_report,
    python_lines,
)

if TYPE_CHECKING:
    from pathlib import Path

_CEILING = load_repository_paradigm().parameter_defaults("size")["code_effective_lines"]
_MODULE = "src/sample/module.py"
_GO = "cmd/sample/sized.go"
_GAP = "repository_paradigm_code_size:"


def test_a_file_under_the_ceiling_passes(tmp_path: Path) -> None:
    """A file whose physical lines fit cannot exceed the ceiling, so it is not a gap."""
    files = {**CONFORMING, _MODULE: python_lines(_CEILING - 1)}
    assert paradigm_report(tmp_path, files)["required_gaps"] == []


def test_a_file_over_the_ceiling_in_physical_lines_is_still_measured(
    tmp_path: Path,
) -> None:
    """The short-circuit decides only files it can decide; the measurement keeps deciding the rest.

    The source is longer than the ceiling in physical lines and exactly at it in effective lines,
    so a reader that trusted the physical count alone would report a gap and the measurement does
    not. Nothing internal is patched: the outcome is the public one.
    """
    source = '"""' + "documentation\n" * 600 + '"""\n' + python_lines(_CEILING)
    report = paradigm_report(tmp_path, {**CONFORMING, _MODULE: source})
    assert report["required_gaps"] == []
    assert paradigm_report(tmp_path, {**CONFORMING, _MODULE: source + python_lines(1)})[
        "required_gaps"
    ] == [f"{_GAP}{_MODULE}"]


def test_a_cr_only_source_over_the_ceiling_is_measured(tmp_path: Path) -> None:
    """Terminators the measure normalizes cannot hide a file from the ceiling.

    The measure reads the source through a newline-normalizing stream before tokenizing, so a
    Python file written with CR-only terminators holds `_CEILING + 1` effective lines while a count
    of `"\n"` sees one. The short-circuit must send it to the measure, not past it.
    """
    source = python_lines(_CEILING + 1).replace("\n", "\r")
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
        tmp_path,
        tracked_paths=tuple(files),
        line_endings=conforming_checkout(tuple(files)),
    )
    assert report["required_gaps"] == [f"{_GAP}{_MODULE}"]


def test_a_lexer_file_under_the_ceiling_passes(tmp_path: Path) -> None:
    """A lexer language whose physical lines fit the ceiling is not measured and passes."""
    under = "".join(f"var v{index} = {index}\n" for index in range(_CEILING - 1))
    assert paradigm_report(tmp_path, {**CONFORMING, _GO: under})["required_gaps"] == []


def test_a_lexer_file_over_the_ceiling_is_reported(tmp_path: Path) -> None:
    """A lexer language above the ceiling keeps the measure it had before the short-circuit."""
    over = "".join(f"var v{index} = {index}\n" for index in range(_CEILING + 1))
    report = paradigm_report(tmp_path, {**CONFORMING, _GO: over})
    assert report["required_gaps"] == [f"{_GAP}{_GO}"]
