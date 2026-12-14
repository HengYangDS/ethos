"""A state store that cannot be read, and a schema that refuses, name different codes."""

import shlex
import sqlite3
from pathlib import Path

import pytest

import ethos.adapters.admission.current.authority as current_authority


def _observe(monkeypatch: pytest.MonkeyPatch, raised: Exception, tmp_path: Path):
    def refuse(_root):
        raise raised

    monkeypatch.setattr(current_authority, "leases_by_branch", refuse)
    return current_authority.observe_current_authority(
        root=tmp_path, branch="work/example", actor="agent:test", required=True
    )


def test_a_schema_refusal_keeps_its_registered_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    authority = _observe(monkeypatch, RuntimeError("state_schema_migration_required"), tmp_path)
    assert (authority.verdict, authority.reason) == ("block", "state_schema_migration_required")


@pytest.mark.parametrize(
    "raised",
    [sqlite3.OperationalError("unable to open database file"), PermissionError("denied")],
    ids=["sqlite", "operating-system"],
)
def test_a_store_that_cannot_be_read_names_one_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, raised: Exception
) -> None:
    authority = _observe(monkeypatch, raised, tmp_path)
    assert (authority.verdict, authority.reason) == ("block", "state_store_unreadable")


def test_a_store_or_schema_refusal_is_repaired_by_the_hook_install(tmp_path: Path) -> None:
    store = current_authority.CurrentAuthority(
        "block", "state_store_unreadable", "work/example", "agent:test", {}, "", ""
    )
    reset = current_authority.CurrentAuthority(
        "block",
        "state_schema_migration_requires_reset",
        "work/example",
        "agent:test",
        {},
        "",
        "",
        identity_gaps=("state_schema_migration_requires_reset",),
    )
    plain = ["ethos", "hook", "install", "--root", tmp_path.resolve().as_posix(), "--json"]
    resetting = [
        "ethos",
        "hook",
        "install",
        "--root",
        tmp_path.resolve().as_posix(),
        "--reset-state",
        "--authorize",
        "--json",
    ]
    assert store.recovery(tmp_path) == (shlex.join(plain), True)
    assert reset.recovery(tmp_path) == (shlex.join(resetting), True)
