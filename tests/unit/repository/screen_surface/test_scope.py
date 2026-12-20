"""Tests screen surface scope: declared modules own writes; test and received paths stay out."""

from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.screen_output import SCREEN_OUTPUT
from ethos.repository.paradigm.screen_output import STRUCTURED_LOGGING
from ethos.repository.paradigm.screen_output import screen_output_gaps
from ethos.repository.profile import RepositoryProfileDeclaration
from tests.support.governed_repository import write_tree
from tests.unit.repository.screen_surface.support import PROFILE
from tests.unit.repository.screen_surface.support import SCREEN
from tests.unit.repository.screen_surface.support import screen_gaps

if TYPE_CHECKING:
    from pathlib import Path

_DEFAULT_FILES = {"src/app/run.py": 'COMMAND = ("uv", "run", "--offline")\n'}


@pytest.mark.parametrize(
    ("files", "modules", "received", "expected"),
    [
        (
            {"src/app/presentation.py": "print(result)\n"},
            ("src/app/presentation.py",),
            frozenset(),
            [],
        ),
        (_DEFAULT_FILES, ("src/app/gone.py",), frozenset(), [f"{SCREEN}:{PROFILE}"]),
        (
            {"internal/terminal/render.go": "package main\n\nfunc main() {\n\tfmt.Println(r)\n}\n"},
            ("internal/terminal/",),
            frozenset(),
            [],
        ),
        (
            {"src/app/cli.py": "print(result)\n"},
            (),
            frozenset(),
            [f"{SCREEN}:src/app/cli.py"],
        ),
        ({"tests/test_cli.py": "print(captured)\n"}, (), frozenset(), []),
        (
            {"vendor/lib/print.go": "package main\n\nfunc main() {\n\tfmt.Println(result)\n}\n"},
            (),
            frozenset({"vendor/lib/print.go"}),
            [],
        ),
        ({"src/app/cli.test.ts": "console.log(captured)\n"}, (), frozenset(), []),
        ({"src/app/View.spec.tsx": "console.log(captured)\n"}, (), frozenset(), []),
        ({"src/app/View.test.jsx": "console.log(captured)\n"}, (), frozenset(), []),
    ],
    ids=[
        "declared-module",
        "stale-entry",
        "directory-root",
        "stdout-outside",
        "test-file",
        "received",
        "typescript-test-file",
        "tsx-spec-file",
        "jsx-test-file",
    ],
)
def test_screen_output_reports_writes_outside_declared_modules_and_compact_json(
    tmp_path: Path,
    *,
    files: dict[str, str],
    modules: tuple[str, ...],
    received: frozenset[str],
    expected: list[str],
) -> None:
    """Only declared modules write the screen; compact JSON reports even inside one."""
    assert sorted(screen_gaps(tmp_path, files, modules=modules, received=received)) == expected


def test_the_screen_obligations_report_and_do_not_block() -> None:
    """Both obligations enter as reporting, so their gaps never block."""
    paradigm = load_repository_paradigm()
    assert {SCREEN_OUTPUT, STRUCTURED_LOGGING} <= set(paradigm.reporting)


def test_an_invalid_profile_reports_nothing(tmp_path: Path) -> None:
    """An invalid profile is reported by the profile check; the screen scan stays quiet."""
    write_tree(tmp_path, {"src/app/cli.py": "print(result)\n", PROFILE: "not = [valid\n"})
    tracked = frozenset({"src/app/cli.py", PROFILE})
    gaps = screen_output_gaps(load_repository_paradigm(), tmp_path, tracked, tracked)
    assert list(gaps) == []


@pytest.mark.parametrize(
    "payload",
    [
        {"screen": {"modules": "src/app/cli.py"}},
        {"screen": {"modules": [1]}},
        {"screen": {"module": ["src/app/cli.py"]}},
        {"screen": ["src/app/cli.py"]},
    ],
    ids=["string-not-list", "number-entry", "unknown-key", "list-not-table"],
)
def test_a_malformed_screen_section_is_refused(payload: dict[str, object]) -> None:
    """The profile declaration refuses a screen section whose shape is not a list of paths."""
    with pytest.raises(ValidationError):
        RepositoryProfileDeclaration.model_validate({"profile_id": "sample", **payload})
