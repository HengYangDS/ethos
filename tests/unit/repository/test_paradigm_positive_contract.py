"""Tests state positive contracts: a denied value that only history holds is a reported gap."""

from typing import TYPE_CHECKING

import pytest

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.paradigm.positive_contract import positive_contract_gaps
from tests.support.governed_repository import write_tree

if TYPE_CHECKING:
    from pathlib import Path

_SOURCE = {"src/app/run.py": 'COMMAND = ("uv", "run", "--offline")\n'}


def _gaps(root: Path, files: dict[str, str]) -> dict[str, str]:
    write_tree(root, {**_SOURCE, **files})
    tracked = frozenset({*_SOURCE, *files})
    gaps = positive_contract_gaps(load_repository_paradigm(), root, tracked, tracked)
    return {gap.required_gap: gap.repair for gap in gaps}


@pytest.mark.parametrize(
    ("files", "expected"),
    [
        ({"tests/test_layout.py": 'assert not (ROOT / "tools/old.py").exists()\n'}, "tools/old.py"),
        ({"tests/test_cli.py": 'assert "--offline" not in command\n'}, None),
        ({"tests/test_cli.py": 'write(ROOT / "docs/a.md")\nassert "docs/a.md" not in r\n'}, None),
        (
            {
                "tests/test_g.py": 'assert "registry" not in gates\n',
                "CHANGELOG.md": "- registry\n",
                "docs/decisions/dr-0001-gates.md": "registry\n",
            },
            "registry",
        ),
        ({"cmd/app/main_test.go": 'if strings.Contains(out, "legacy mode") {\n'}, "legacy mode"),
        ({"tests/test_m.py": 'assert not hasattr(module, "set_" + "mode")\n'}, "set_mode"),
        ({"tests/test_m.py": 'assert "set_" + r"mode" not in names\n'}, "set_mode"),
        ({"tests/test_m.py": 'assert not hasattr(module, rr"set_mode")\n'}, None),
        (
            {
                "tests/test_m.py": 'assert "set_mode" not in names\n',
                "src/app/model.py": "def set_model() -> None:\n    pass\n",
            },
            "set_mode",
        ),
        (
            {
                "tests/test_cli.py": 'assert "--offline" not in command\n',
                ".ethos/profile.toml": "not = [valid\n",
            },
            "--offline",
        ),
        ({"cmd/app/main_test.go": 'assert.NotContains(tt, out, "legacy mode")\n'}, "legacy mode"),
        ({"tests/test_m.py": 'assert "mode" not in names\n', "tests/helpers.py": "mode\n"}, None),
        (
            {
                "tests/test_cli.py": 'assert "--offline" not in command\n',
                "src/app/run.py": 'COMMAND = ("uv", "run", "--offline-mode")\n',
            },
            "--offline",
        ),
        (
            {
                "tests/test_cfg.py": 'assert "old.flag" not in settings\n',
                "src/app/cfg.py": 'OLD = "old.flag.v2"\n',
            },
            "old.flag",
        ),
        (
            {
                "tests/test_paths.py": 'assert "tools/old.py" not in files\n',
                "src/app/paths.py": 'BACKUP = "tools/old.py.bak"\n',
            },
            "tools/old.py",
        ),
        (
            {
                "tests/test_cli.py": 'assert "offline-mode" not in command\n',
                "src/app/run.py": 'COMMAND = ("uv", "run", "--offline-mode")\n',
            },
            "offline-mode",
        ),
        (
            {
                "tests/test_cfg.py": 'assert "old.flag" not in settings\n',
                "src/app/cfg.py": 'OLD = "com.example.old.flag"\n',
            },
            "old.flag",
        ),
        ({"tests/run.test.mjs": 'assert.ok(!text.includes("gitlab"));\n'}, "gitlab"),
        ({"tests/test_m.py": 'assert f"{x}-old" not in names\n'}, None),
    ],
    ids=[
        "retired-file",
        "product-value",
        "own-fixture",
        "history-only",
        "go",
        "joined",
        "joined-prefix",
        "invalid-prefix",
        "boundary",
        "invalid-profile",
        "go-table",
        "helper-module",
        "longer-flag",
        "longer-dotted",
        "longer-path",
        "suffix-flag",
        "suffix-dotted",
        "javascript",
        "f-string",
    ],
)
def test_a_negated_assertion_is_a_gap_only_when_history_alone_holds_its_value(
    tmp_path: Path, *, files: dict[str, str], expected: str | None
) -> None:
    """A denied value that the product, a helper or the test itself holds is a positive check."""
    test = next(path for path in files if path.endswith((".py", ".go", ".mjs")))
    gaps = _gaps(tmp_path, files)

    assert list(gaps) == ([f"repository_paradigm_positive_contract:{test}"] if expected else [])
    assert all(f"line 1 denies {expected!r}" in repair for repair in gaps.values())


def test_the_obligation_reports_and_does_not_block() -> None:
    """A new obligation enters as reporting."""
    assert "positive-contract" in load_repository_paradigm().reporting
