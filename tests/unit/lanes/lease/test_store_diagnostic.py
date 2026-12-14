"""A store refusal reports its sqlite condition, never the store's own message.

The survey found nothing that covers this: no installed skill or CLI builds the diagnostic, and
the helper it tests is four lines inside the lease command package.
"""

import sqlite3
from pathlib import Path

from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import (
    store_unavailable_diagnostic,
)


def test_a_store_condition_is_reported_without_the_store_message(tmp_path: Path) -> None:
    database = tmp_path / "state.sqlite"
    holder = sqlite3.connect(database)
    holder.execute("BEGIN IMMEDIATE")
    try:
        contender = sqlite3.connect(database, timeout=0)
        try:
            contender.execute("BEGIN IMMEDIATE")
        except sqlite3.OperationalError as error:
            assert store_unavailable_diagnostic(error) == {
                "kind": "store_unavailable",
                "message": "SQLITE_BUSY",
            }
        else:
            raise AssertionError("a held write lock was not refused")
        finally:
            contender.close()
    finally:
        holder.close()


def test_an_error_without_a_condition_is_named_by_its_class() -> None:
    assert store_unavailable_diagnostic(sqlite3.OperationalError("no such table")) == {
        "kind": "store_unavailable",
        "message": "OperationalError",
    }
