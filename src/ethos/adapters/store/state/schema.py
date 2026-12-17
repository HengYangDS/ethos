"""Shared ignored SQLite state schema owner."""

import json
import sqlite3
from contextlib import closing
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Literal

from ethos.adapters.repo.git import git_common_dir
from ethos.contracts.coordination import LaneLease
from ethos.repository.paradigm.parameters import seconds

if TYPE_CHECKING:
    from collections.abc import Generator

# The Lease relation's own declaration: the created table and the shape a reader accepts come
# from this one place, as the binding table's do. A column added, retyped, made nullable, or
# moved off the key can never read as the relation this release writes.
_LEASE_DECLARATIONS = (
    ("lane_ref", "text primary key", False, True),
    ("holder_ref", "text not null", True, False),
    ("generation", "integer not null check (generation >= 1)", True, False),
    ("expires_at", "text not null", True, False),
)
SCHEMA = (
    "create table if not exists leases ("
    + ",\n      ".join(
        f"{name} {declared}" for name, declared, _notnull, _primary_key in _LEASE_DECLARATIONS
    )
    + ")",
)
# The holder binding a mint records lives beside the Lease, one row per lane, so the Lease relation
# keeps the four columns that every earlier ETHOS reads and validates. The row names the holder and
# generation it was minted for, and a reader joins on both: a Lease that an earlier release wrote
# for another holder or generation never inherits a binding left behind.
_BINDING_DECLARATIONS = (
    ("lane_ref", "text primary key", False, True),
    ("holder_ref", "text not null", True, False),
    ("generation", "integer not null check (generation >= 1)", True, False),
    ("expires_at", "text not null", True, False),
    ("binding_json", "text not null", True, False),
)
# One declaration owns the created table and the exact shape a reader accepts: name, type, and
# whether the column refuses nulls or is the primary key. A column added, retyped or made
# nullable in the schema can never read as another shape.
BINDING_SCHEMA = (
    "create table if not exists lease_bindings ("
    + ",\n      ".join(
        f"{name} {declared}" for name, declared, _notnull, _primary_key in _BINDING_DECLARATIONS
    )
    + ")"
)
_COLUMNS = tuple(name for name, _declared, _notnull, _primary_key in _LEASE_DECLARATIONS)
_LEASE_SHAPE = tuple(
    (name, declared.split()[0].upper(), int(notnull), int(primary_key), 0)
    for name, declared, notnull, primary_key in _LEASE_DECLARATIONS
)
_BINDING_SHAPE = tuple(
    (name, declared.split()[0].upper(), int(notnull), int(primary_key), 0)
    for name, declared, notnull, primary_key in _BINDING_DECLARATIONS
)
_LEGACY_COLUMNS = ("id", "subject", "owner", "expires_at", "payload_json")


def _lease_table_exists(connection: sqlite3.Connection) -> bool:
    return (
        connection.execute(
            "select 1 from sqlite_master where type = 'table' and name = 'leases'"
        ).fetchone()
        is not None
    )


def _column_names(connection: sqlite3.Connection) -> tuple[str, ...]:
    return tuple(str(row[1]) for row in connection.execute("pragma table_xinfo(leases)"))


def _legacy_lease_schema(connection: sqlite3.Connection) -> bool:
    if _column_names(connection) != _LEGACY_COLUMNS:
        return False
    indexes = {
        (str(row[1]), bool(row[2]), str(row[3]), bool(row[4]))
        for row in connection.execute("pragma index_list(leases)")
    }
    if indexes != {
        ("leases_subject_unique", True, "c", False),
        ("sqlite_autoindex_leases_1", True, "pk", False),
    }:
        return False
    keys = tuple(
        (str(row[2]), bool(row[3]), str(row[4]).upper())
        for row in connection.execute("pragma index_xinfo(leases_subject_unique)")
        if row[5]
    )
    return (
        keys == (("subject", False, "BINARY"),)
        and not connection.execute(
            "select 1 from sqlite_master where type = 'trigger' and tbl_name = 'leases'"
        ).fetchone()
    )


def _validate_lease_schema(connection: sqlite3.Connection) -> None:
    # `table_xinfo` reports generated and virtual-table columns that `table_info` omits, so the
    # shape below sees every column a reader would meet, and its hidden flag (item 6: 0 is an
    # ordinary column, 2 generated, 3 a virtual-table hidden column) refuses a generated column
    # that kept a declared name and nullability.
    shape = tuple(
        (str(item[1]), str(item[2]).upper(), int(item[3]), int(item[5]), int(item[6]))
        for item in connection.execute("pragma table_xinfo(leases)")
    )
    if shape != _LEASE_SHAPE:
        msg = "state_schema_lease_table_definition_mismatch"
        raise RuntimeError(msg)
    indexes = tuple(
        (bool(row[2]), str(row[3]), bool(row[4]))
        for row in connection.execute("pragma index_list(leases)")
    )
    if indexes != ((True, "pk", False),):
        msg = "state_schema_lease_index_present"
        raise RuntimeError(msg)
    if connection.execute(
        "select 1 from sqlite_master where type = 'trigger' and tbl_name = 'leases'"
    ).fetchone():
        msg = "state_schema_lease_trigger_present"
        raise RuntimeError(msg)


def read_only_state_uri(db_path: Path) -> str:
    """Return a SQLite URI that cannot create or mutate state sidecars."""
    return f"{db_path.resolve().as_uri()}?mode=ro"


def local_state_root(root: Path) -> Path:
    """Return the Git-common state root inside the Git common directory."""
    common = git_common_dir(root)
    if not common:
        msg = "git_common_directory_unavailable"
        raise ValueError(msg)
    return Path(common) / "ethos"


def state_database(root: Path) -> Path:
    """Return the one repository-local state database shared by all worktrees."""
    return local_state_root(root) / "state.sqlite"


@contextmanager
def state_transaction(
    db_path: Path, *, wal: bool = False, create: bool = False
) -> Generator[sqlite3.Connection]:
    """Open the state database's write transaction under the one declared lock wait.

    Every writer takes the same reserved lock with `timeout.lock_seconds`, so a busy store
    refuses after one declared deadline rather than SQLite's five-second default at each call
    site. A block that returns normally commits; one that raises rolls back, and a block that
    committed for itself leaves nothing for the final commit to do. A rollback that itself
    fails is kept as a note, so the block's own outcome still leads its caller.

    `create` makes the state directory and the database, and only a writer that mints the store
    passes it (a Lease's acquisition, a hook runtime's activation). Every other writer reads an
    absent store as an empty one held in memory: each of them first requires an existing Lease,
    so it refuses with its own code (a missing Lease) and mints no empty database behind it.
    """
    absent = not create and not db_path.exists()
    if create:
        db_path.parent.mkdir(parents=True, exist_ok=True)
    target = ":memory:" if absent else db_path
    with closing(sqlite3.connect(target, timeout=seconds("lock"))) as connection:
        connection.execute("pragma foreign_keys = on")
        if wal:
            connection.execute("pragma journal_mode = wal")
        connection.execute("begin immediate")
        try:
            yield connection
            connection.commit()
        except BaseException as error:
            if connection.in_transaction:
                try:
                    connection.rollback()
                except sqlite3.Error as rollback_error:
                    error.add_note(f"rollback failed: {type(rollback_error).__name__}")
            raise


def initialize_state_connection(connection: sqlite3.Connection) -> None:
    """Create or validate the one minimal Lease relation inside a transaction."""
    if not connection.in_transaction:
        msg = "state_schema_transaction_required"
        raise RuntimeError(msg)
    if not _lease_table_exists(connection):
        connection.execute(SCHEMA[0])
    _validate_lease_schema(connection)
    connection.execute(BINDING_SCHEMA)
    if binding_table_state(connection) != "readable":
        # A table of another shape cannot be repaired here: dropping it would destroy the rows a
        # session may still own, and every write against it would fail on a missing column. It is
        # a schema-state refusal, as every sibling in this module is.
        msg = "state_schema_binding_table_incompatible"
        raise RuntimeError(msg)


def binding_table_state(
    connection: sqlite3.Connection,
) -> Literal["absent", "readable", "unreadable"]:
    """Classify the binding table as absent, readable, or present in another shape."""
    found = connection.execute(
        "select 1 from sqlite_master where type = 'table' and name = 'lease_bindings'"
    ).fetchone()
    if found is None:
        return "absent"
    shape = tuple(
        (str(item[1]), str(item[2]).upper(), int(item[3]), int(item[5]), int(item[6]))
        for item in connection.execute("pragma table_xinfo(lease_bindings)")
    )
    if shape != _BINDING_SHAPE:
        return "unreadable"
    # A right-shaped table with an index beside its key, or a trigger that rewrites a row, is
    # not the relation this release writes; the same standard decides the Lease table.
    indexes = tuple(
        (bool(row[2]), str(row[3]), bool(row[4]))
        for row in connection.execute("pragma index_list(lease_bindings)")
    )
    if (
        indexes != ((True, "pk", False),)
        or connection.execute(
            "select 1 from sqlite_master where type = 'trigger' and tbl_name = 'lease_bindings'"
        ).fetchone()
    ):
        return "unreadable"
    return "readable"


def state_schema_state(connection: sqlite3.Connection) -> str:
    """Classify the only admitted current and previous Lease schemas."""
    if not _lease_table_exists(connection):
        return "absent"
    try:
        _validate_lease_schema(connection)
    except RuntimeError:
        return "legacy" if _legacy_lease_schema(connection) else "incompatible"
    return "current"


def state_schema_report(root: Path) -> dict[str, object]:
    """Observe the exact Git-common Lease schema without mutating it."""
    database = state_database(root)
    report: dict[str, object] = {
        "path": database.as_posix(),
        "expected_state": "current",
        "expected_columns": list(_COLUMNS),
    }
    if not database.exists():
        return report | {
            "observed_state": "absent",
            "observed_columns": [],
            "row_count": 0,
            "binding_state": "absent",
        }
    try:
        with closing(sqlite3.connect(read_only_state_uri(database), uri=True)) as connection:
            observed = state_schema_state(connection)
            columns = list(_column_names(connection)) if _lease_table_exists(connection) else []
            row_count = (
                int(connection.execute("select count(*) from leases").fetchone()[0])
                if _lease_table_exists(connection)
                else 0
            )
            binding = binding_table_state(connection)
    except sqlite3.Error as error:
        return report | {
            "observed_state": "unreadable",
            "observed_columns": [],
            "row_count": 0,
            "binding_state": "unknown",
            "error": str(error) or error.__class__.__name__,
        }
    return report | {
        "observed_state": observed,
        "observed_columns": columns,
        "row_count": row_count,
        "binding_state": binding,
    }


def prepare_state_transition(
    connection: sqlite3.Connection, *, reset: bool = False
) -> dict[str, object]:
    """Stage one terminal Lease schema transition inside the caller transaction."""
    if not connection.in_transaction:
        msg = "state_schema_transaction_required"
        raise RuntimeError(msg)
    before = state_schema_state(connection)
    if before == "current":
        row_count = int(connection.execute("select count(*) from leases").fetchone()[0])
        binding = binding_table_state(connection)
        if binding == "readable":
            return {
                "before": before,
                "after": "current",
                "state": "recognized",
                "row_count": row_count,
                "bindings_dropped": 0,
            }
        if binding == "absent":
            # A relation of this release's own shape whose binding table is missing holds no
            # binding row, so creating the table keeps every Lease and loses none. That is not a
            # reset: an install completing a store a previous release left half-written needs no
            # authorization.
            connection.execute(BINDING_SCHEMA)
            return {
                "before": before,
                "after": "current",
                "state": "binding-created",
                "row_count": row_count,
                "bindings_dropped": 0,
            }
        if not reset:
            # A binding table of another shape refuses every Lease write, so recognizing the
            # relation as it stands would leave the one named repair a no-op. The refusal is the
            # same gap `initialize_state_connection` raises, and the authorized reset below is
            # its repair.
            msg = "state_schema_binding_table_incompatible"
            raise RuntimeError(msg)
        # Rows in that table cannot be read by this release, so keeping them buys nothing; the
        # reset trades them for a writable relation and keeps the Leases, which are the state a
        # session still owns. The rows cannot be told from a newer release's, so the count is
        # reported and the reset needs explicit authorization. A rebuilt table holds no binding,
        # so no later Lease inherits one.
        dropped = _binding_row_count(connection)
        connection.execute("drop table if exists lease_bindings")
        connection.execute(BINDING_SCHEMA)
        return {
            "before": before,
            "after": "current",
            "state": "binding-rebuilt",
            "row_count": row_count,
            "bindings_dropped": dropped,
        }
    # A Lease relation rebuilt from nothing or from the legacy shape has no binding to keep. The
    # drop runs in the branch that rebuilds, after every refusal, so a refused transition leaves
    # the store exactly as it found it; a binding table beside such a relation is counted before
    # it goes, read or not, so an authorized rebuild never destroys rows silently.
    if before == "absent":
        dropped = _binding_row_count(connection)
        connection.execute("drop table if exists lease_bindings")
        connection.execute(SCHEMA[0])
        _validate_lease_schema(connection)
        return {
            "before": before,
            "after": "current",
            "state": "initialized",
            "row_count": 0,
            "bindings_dropped": dropped,
        }
    if reset:
        dropped = _binding_row_count(connection)
        connection.execute("drop table if exists lease_bindings")
        connection.execute("drop table leases")
        connection.execute(SCHEMA[0])
        _validate_lease_schema(connection)
        return {
            "before": before,
            "after": "current",
            "state": "reset",
            "row_count": 0,
            "bindings_dropped": dropped,
        }
    if before != "legacy":
        msg = "state_schema_migration_requires_reset"
        raise RuntimeError(msg)
    rows = _legacy_projection(connection)
    dropped = _binding_row_count(connection)
    connection.execute("drop table if exists lease_bindings")
    connection.execute("drop table leases")
    connection.execute(SCHEMA[0])
    connection.executemany(
        "insert into leases(lane_ref, holder_ref, generation, expires_at) values (?, ?, ?, ?)",
        rows,
    )
    _validate_lease_schema(connection)
    return {
        "before": before,
        "after": "current",
        "state": "migrated",
        "row_count": len(rows),
        "bindings_dropped": dropped,
    }


def _binding_row_count(connection: sqlite3.Connection) -> int:
    """Count the binding rows a rebuild drops, whether or not this release can read them."""
    if binding_table_state(connection) == "absent":
        return 0
    return int(connection.execute("select count(*) from lease_bindings").fetchone()[0])


def _legacy_projection(connection: sqlite3.Connection) -> list[tuple[str, str, int, str]]:
    projected: list[tuple[str, str, int, str]] = []
    try:
        rows = connection.execute(
            "select id, subject, owner, expires_at, payload_json from leases order by subject"
        )
        for lease_id, subject, owner, expires_at, payload_json in rows:
            payload = json.loads(str(payload_json))
            _reject_legacy_row(invalid=not isinstance(payload, dict))
            generation = payload.get("epoch")
            _reject_legacy_row(
                invalid=payload.get("lease_id") not in {None, lease_id}
                or payload.get("lane_ref") != subject
                or payload.get("holder_ref") != owner
                or payload.get("expires_at") != expires_at
                or isinstance(generation, bool)
                or not isinstance(generation, int)
            )
            lease = LaneLease.model_validate(
                {
                    "lane_ref": subject,
                    "holder_ref": owner,
                    "generation": generation,
                    "expires_at": datetime.fromisoformat(str(expires_at)),
                }
            )
            projected.append(
                (
                    lease.lane_ref,
                    lease.holder_ref.serialize(),
                    lease.generation,
                    lease.expires_at.isoformat(),
                )
            )
    except (TypeError, ValueError) as error:
        # `json.JSONDecodeError` is a `ValueError`, so the tuple already covers a payload that
        # is not JSON; the registered gap names the repair, and the cause carries the detail.
        msg = "state_schema_migration_requires_reset"
        raise RuntimeError(msg) from error
    return projected


def _reject_legacy_row(*, invalid: bool) -> None:
    if invalid:
        raise TypeError


def validate_current_lease_schema(connection: sqlite3.Connection) -> bool:
    """Validate an existing terminal Lease table without mutating it."""
    if not _lease_table_exists(connection):
        return False
    if _legacy_lease_schema(connection):
        msg = "state_schema_migration_required"
        raise RuntimeError(msg)
    _validate_lease_schema(connection)
    return True
