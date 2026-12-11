"""The code ceiling decides from physical lines before it measures effective lines."""

from typing import TYPE_CHECKING

import ethos.repository.paradigm.size as size_module
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.report import repository_paradigm_report
from ethos.repository.paradigm.size import code_size_gaps
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import conforming_checkout
from tests.support.paradigm import paradigm_report
from tests.support.paradigm import python_lines

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

_CEILING = load_repository_paradigm().parameter_defaults("size")["code_effective_lines"]
_MODULE = "src/sample/module.py"
_GO = "cmd/sample/sized.go"
_GAP = "repository_paradigm_code_size:"


def test_a_file_under_the_ceiling_in_physical_lines_is_not_measured(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A file whose physical lines fit cannot exceed the ceiling; measuring it is wasted work."""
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


def test_a_file_over_the_ceiling_in_physical_lines_is_still_measured(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The short-circuit decides only files it can decide; the rest keep the full measure."""
    source = '"""' + "documentation\n" * 600 + '"""\n' + python_lines(_CEILING)
    measured: list[str] = []
    real = size_module.effective_lines

    def record(language: object, text: str) -> int:
        measured.append(text)
        return real(language, text)  # type: ignore[arg-type]

    monkeypatch.setattr(size_module, "effective_lines", record)
    report = paradigm_report(tmp_path, {**CONFORMING, _MODULE: source})
    assert source in measured
    assert python_lines(1) not in measured
    assert report["required_gaps"] == []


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


def test_a_lexer_file_under_the_ceiling_passes(tmp_path: Path) -> None:
    """A lexer language whose physical lines fit the ceiling is not measured and passes."""
    under = "".join(f"var v{index} = {index}\n" for index in range(_CEILING - 1))
    assert paradigm_report(tmp_path, {**CONFORMING, _GO: under})["required_gaps"] == []


def test_a_lexer_file_over_the_ceiling_is_reported(tmp_path: Path) -> None:
    """A lexer language above the ceiling keeps the measure it had before the short-circuit."""
    over = "".join(f"var v{index} = {index}\n" for index in range(_CEILING + 1))
    report = paradigm_report(tmp_path, {**CONFORMING, _GO: over})
    assert report["required_gaps"] == [f"{_GAP}{_GO}"]
