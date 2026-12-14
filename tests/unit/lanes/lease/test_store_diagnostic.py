"""A store refusal reports its sqlite condition or errno name, never its own message."""

import errno
import sqlite3
from contextlib import closing
from pathlib import Path

from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import (
    store_unavailable_diagnostic,
)


def test_a_store_condition_is_reported_without_the_store_message(tmp_path: Path) -> None:
    database = tmp_path / "state.sqlite"
    with closing(sqlite3.connect(database)) as holder:
        holder.execute("BEGIN IMMEDIATE")
        with closing(sqlite3.connect(database, timeout=0)) as contender:
            try:
                contender.execute("BEGIN IMMEDIATE")
            except sqlite3.OperationalError as error:
                assert store_unavailable_diagnostic(error) == {
                    "kind": "store_unavailable",
                    "message": "SQLITE_BUSY",
                }
            else:
                raise AssertionError("a held write lock was not refused")


def test_an_operating_system_error_is_named_by_its_errno(tmp_path: Path) -> None:
    error = PermissionError(errno.EACCES, "Permission denied", str(tmp_path / "state.sqlite"))
    assert store_unavailable_diagnostic(error) == {
        "kind": "store_unavailable",
        "message": "EACCES",
    }


def test_an_error_without_a_condition_is_named_by_its_class() -> None:
    assert store_unavailable_diagnostic(sqlite3.OperationalError("no such table")) == {
        "kind": "store_unavailable",
        "message": "OperationalError",
    }
