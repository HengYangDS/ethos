"""The directory fan-out ceiling: a directory holds at most the declared count of files."""

from typing import TYPE_CHECKING

import pytest

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from tests.support.paradigm import CONFORMING
from tests.support.paradigm import paradigm_report

if TYPE_CHECKING:
    from pathlib import Path

_RULES = ".ethos/rules.toml"
_CEILING = load_repository_paradigm().parameter_defaults("structure")["directory_files"]


def _flat(directory: str, count: int) -> dict[str, str]:
    return {f"{directory}/f{index:03d}.txt": "text\n" for index in range(count)}


def _named(report: dict) -> list[dict]:
    return [gap for gap in report["gaps"] if gap["obligation"] == "directory-fan-out"]


def test_the_default_ceiling_is_declared() -> None:
    assert _CEILING == 50
    assert {
        row.bound for row in load_repository_paradigm().parameter if row.group == "structure"
    } == {200}


def test_a_directory_over_the_ceiling_is_reported_with_its_count_and_repair(
    tmp_path: Path,
) -> None:
    report = paradigm_report(tmp_path, {**CONFORMING, **_flat("content/flat", _CEILING + 1)})
    [gap] = _named(report)
    assert gap["carrier"] == "content/flat"
    assert gap["repair"] == (
        f"content/flat holds {_CEILING + 1} files directly; split it by capability into "
        f"subdirectories, each holding at most {_CEILING} files"
    )
    assert report["required_gaps"] == []
    assert "repository_paradigm_directory_fan_out:content/flat" in report["reported_gaps"]


def test_a_directory_at_the_ceiling_is_not_reported(tmp_path: Path) -> None:
    report = paradigm_report(tmp_path, {**CONFORMING, **_flat("content/flat", _CEILING)})
    assert _named(report) == []


def test_received_files_are_not_counted(tmp_path: Path) -> None:
    files = {**CONFORMING, **_flat("content/flat", _CEILING + 1)}
    received = tuple(path for path in files if path.startswith("content/flat/"))
    report = paradigm_report(tmp_path, files, received=received)
    assert _named(report) == []


@pytest.mark.parametrize(
    ("directory", "extra"),
    [
        ("openspec/changes/archive/flat", {}),
        ("evidence/flat", {}),
        ("docs/archive/flat", {}),
        ("content/records/flat", {"record_roots": ["content/records/"]}),
        ("docs/decisions", {}),
    ],
    ids=[
        "immutable-root",
        "retained-root",
        "docs-archive",
        "profile-record-root",
        "decision-records-home",
    ],
)
def test_files_under_a_record_or_retained_root_are_not_counted(
    tmp_path: Path, directory: str, extra: dict
) -> None:
    profile = 'profile_id = "sample"\n' + "".join(
        f"record_roots = {value!r}\n".replace("'", '"') for value in extra.values()
    )
    files = {
        **CONFORMING,
        ".ethos/profile.toml": profile,
        **_flat(directory, _CEILING + 1),
    }
    report = paradigm_report(tmp_path, files)
    assert _named(report) == []


def test_a_repository_may_tighten_the_ceiling(tmp_path: Path) -> None:
    rules = "[paradigm.structure]\ndirectory_files = 10\n"
    report = paradigm_report(tmp_path, {**CONFORMING, _RULES: rules, **_flat("content/flat", 11)})
    gap = next(gap for gap in _named(report) if gap["carrier"] == "content/flat")
    assert "at most 10 files" in gap["repair"]


def test_a_repository_raises_the_ceiling_with_its_reason(tmp_path: Path) -> None:
    rules = (
        "[paradigm.structure]\ndirectory_files = 100\n"
        '[paradigm.structure.reasons]\ndirectory_files = "One table per release."\n'
    )
    report = paradigm_report(tmp_path, {**CONFORMING, _RULES: rules, **_flat("content/flat", 60)})
    assert _named(report) == []
    assert report["deviations"] == [
        {
            "parameter": "structure.directory_files",
            "value": 100,
            "default": _CEILING,
            "reason": "One table per release.",
        }
    ]


def test_a_raised_ceiling_without_its_reason_keeps_the_default(tmp_path: Path) -> None:
    rules = "[paradigm.structure]\ndirectory_files = 100\n"
    report = paradigm_report(tmp_path, {**CONFORMING, _RULES: rules, **_flat("content/flat", 60)})
    [gap] = _named(report)
    assert f"at most {_CEILING} files" in gap["repair"]
    assert (
        f"repository_paradigm_structure_declaration:{_RULES}:paradigm.structure.directory_files"
        in report["required_gaps"]
    )


def test_the_repository_root_is_named_in_words(tmp_path: Path) -> None:
    files = {**CONFORMING, **{f"root-{index:03d}.txt": "text\n" for index in range(_CEILING + 1)}}
    report = paradigm_report(tmp_path, files)
    gap = next(gap for gap in _named(report) if gap["carrier"] == ".")
    assert gap["repair"].startswith("the repository root holds ")
    assert gap["repair"].endswith(f"each holding at most {_CEILING} files")


def test_an_invalid_profile_exempts_no_decisions_home(tmp_path: Path) -> None:
    files = {
        **CONFORMING,
        ".ethos/profile.toml": "unknown-key = 1\n",
        **_flat("docs/decisions", _CEILING + 1),
    }
    report = paradigm_report(tmp_path, files)
    assert any(gap["carrier"] == "docs/decisions" for gap in _named(report))
