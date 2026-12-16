"""Preserve canonical state schema and fail closed on contradictory legacy data."""

import json
import sqlite3
from contextlib import closing
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.store.state.lease.projection as lease_projection
import ethos.adapters.store.state.schema as schema
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.lease.lifecycle.transitions import commit_or_uncertain
from ethos.contracts.outcome import error_verdict
from ethos.repository.paradigm.parameters import seconds
from tests.support.governed_repository import SOURCE_HOLDER

if TYPE_CHECKING:
    from pathlib import Path


def _canonical_connection(path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(path)
    connection.execute("begin immediate")
    schema.initialize_state_connection(connection)
    connection.commit()
    return connection


def _legacy_connection(path: Path, *, payload: dict[str, object]) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.execute(
        "create table leases ("
        "id text primary key, subject text not null, owner text not null, "
        "expires_at text not null, payload_json text not null)"
    )
    connection.execute("create unique index leases_subject_unique on leases(subject)")
    connection.execute(
        "insert into leases(id, subject, owner, expires_at, payload_json) values (?, ?, ?, ?, ?)",
        (
            "lease:legacy",
            "work/example",
            "agent:test:case:owner",
            "2026-08-31T00:00:00+00:00",
            json.dumps(payload, sort_keys=True),
        ),
    )
    connection.commit()
    return connection


def test_state_schema_public_paths_are_git_common_and_read_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    common = tmp_path / ".git"
    monkeypatch.setattr(schema, "git_common_dir", lambda _root: common.as_posix())

    database = schema.state_database(tmp_path)

    assert database == common / "ethos/state.sqlite"
    assert schema.read_only_state_uri(database).endswith("/.git/ethos/state.sqlite?mode=ro")


def test_state_schema_report_exposes_observed_and_expected_shape(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    common = tmp_path / ".git"
    common.mkdir()
    monkeypatch.setattr(schema, "git_common_dir", lambda _root: common.as_posix())
    payload = {
        "lane_ref": "work/example",
        "holder_ref": "agent:test:case:owner",
        "epoch": 3,
        "expires_at": "2026-08-31T00:00:00+00:00",
    }
    connection = _legacy_connection(schema.state_database(tmp_path), payload=payload)
    connection.close()

    assert schema.state_schema_report(tmp_path) == {
        "path": (common / "ethos/state.sqlite").as_posix(),
        "expected_state": "current",
        "expected_columns": ["lane_ref", "holder_ref", "generation", "expires_at"],
        "observed_state": "legacy",
        "observed_columns": ["id", "subject", "owner", "expires_at", "payload_json"],
        "row_count": 1,
        "binding_state": "absent",
    }


def test_state_schema_fails_closed_without_a_git_common_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(schema, "git_common_dir", lambda _root: "")

    with pytest.raises(ValueError, match="git_common_directory_unavailable"):
        schema.local_state_root(tmp_path)


def test_state_schema_initialization_requires_a_transaction_and_validates_absence() -> None:
    with closing(sqlite3.connect(":memory:")) as connection:
        assert schema.validate_current_lease_schema(connection) is False
        with pytest.raises(RuntimeError, match="state_schema_transaction_required"):
            schema.initialize_state_connection(connection)

        connection.execute("begin immediate")
        schema.initialize_state_connection(connection)
        connection.commit()

        assert schema.validate_current_lease_schema(connection) is True


@pytest.mark.parametrize(
    "mutation",
    [
        "create table leases (id text primary key, subject text not null)",
        (
            "create table leases ("
            "lane_ref text primary key, holder_ref text not null, "
            "generation integer not null, expires_at text not null, extra text)"
        ),
    ],
)
def test_state_schema_rejects_noncanonical_table(mutation: str) -> None:
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.execute(mutation)
        with pytest.raises(RuntimeError, match="state_schema_lease_table_definition_mismatch"):
            schema.validate_current_lease_schema(connection)


@pytest.mark.parametrize("mutation", ["extra-index", "trigger"])
def test_state_schema_rejects_extra_subject_authority_or_triggers(
    tmp_path: Path, mutation: str
) -> None:
    with closing(_canonical_connection(tmp_path / "state.sqlite")) as connection:
        if mutation == "extra-index":
            connection.execute("create index extra_holder on leases(holder_ref)")
            expected = "state_schema_lease_index_present"
        else:
            connection.execute(
                "create trigger lease_guard after insert on leases begin select 1; end"
            )
            expected = "state_schema_lease_trigger_present"
        with pytest.raises(RuntimeError, match=expected):
            schema.validate_current_lease_schema(connection)


def test_state_schema_rejects_a_generated_column_behind_the_canonical_four() -> None:
    """`table_info` omits a generated column, so the validator reads every `table_xinfo` row."""
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.execute(
            "create table leases ("
            "lane_ref text primary key, holder_ref text not null, "
            "generation integer not null check (generation >= 1), expires_at text not null, "
            "extra text generated always as ('x') virtual)"
        )
        # The premise of the case: the canonical four are all `table_info` reports.
        visible = tuple(row[1] for row in connection.execute("pragma table_info(leases)"))
        every = tuple(row[1] for row in connection.execute("pragma table_xinfo(leases)"))
        assert (visible, every) == (
            ("lane_ref", "holder_ref", "generation", "expires_at"),
            ("lane_ref", "holder_ref", "generation", "expires_at", "extra"),
        )

        with pytest.raises(RuntimeError, match="state_schema_lease_table_definition_mismatch"):
            schema.validate_current_lease_schema(connection)


def test_state_transition_projects_the_exact_previous_lease_relation(tmp_path: Path) -> None:
    payload = {
        "lane_incarnation_id": "lane:legacy",
        "lease_id": "lease:legacy",
        "lane_ref": "work/example",
        "holder_ref": "agent:test:case:owner",
        "epoch": 7,
        "issued_at": "2026-08-29T00:00:00+00:00",
        "renewed_at": "2026-08-29T00:00:00+00:00",
        "expires_at": "2026-08-31T00:00:00+00:00",
        "expected_head": "a" * 40,
        "expected_tree": "b" * 40,
        "base_commitment_path": "openspec/changes/example/commitment.toml",
        "base_commitment_bytes_sha256": "c" * 64,
        "base_commitment_digest": "d" * 64,
        "path_scope": ["src/**"],
        "handoff": None,
    }
    with closing(_legacy_connection(tmp_path / "state.sqlite", payload=payload)) as connection:
        connection.execute("begin immediate")

        transition = schema.prepare_state_transition(connection)

        assert transition == {
            "before": "legacy",
            "after": "current",
            "state": "migrated",
            "row_count": 1,
            "bindings_dropped": 0,
        }
        assert connection.execute(
            "select lane_ref, holder_ref, generation, expires_at from leases"
        ).fetchall() == [("work/example", "agent:test:case:owner", 7, "2026-08-31T00:00:00+00:00")]
        assert schema.validate_current_lease_schema(connection) is True


def test_state_transition_requires_explicit_reset_for_contradictory_legacy_row(
    tmp_path: Path,
) -> None:
    payload = {
        "lane_ref": "work/other",
        "holder_ref": "agent:test:case:owner",
        "epoch": 7,
        "expires_at": "2026-08-31T00:00:00+00:00",
    }
    database = tmp_path / "state.sqlite"
    with closing(_legacy_connection(database, payload=payload)) as connection:
        connection.execute("begin immediate")
        with pytest.raises(RuntimeError, match="state_schema_migration_requires_reset"):
            schema.prepare_state_transition(connection)
        connection.rollback()
        connection.execute(schema.BINDING_SCHEMA)

        connection.execute("begin immediate")
        transition = schema.prepare_state_transition(connection, reset=True)
        assert transition == {
            "before": "legacy",
            "after": "current",
            "state": "reset",
            "row_count": 0,
            "bindings_dropped": 0,
        }
        assert connection.execute("select * from leases").fetchall() == []
        # A rebuilt relation keeps no binding a later Lease of the same lane could inherit.
        assert schema.binding_table_state(connection) == "absent"


def test_a_binding_table_of_another_shape_reads_as_unreadable_not_unbound(tmp_path: Path) -> None:
    """A table this release cannot read names no session, and the row it holds stays visible."""
    database = tmp_path / "state.sqlite"
    with closing(_canonical_connection(database)) as connection:
        connection.execute("drop table lease_bindings")
        connection.execute("create table lease_bindings (lane_ref text primary key)")
        connection.execute(
            "insert into leases (lane_ref, holder_ref, generation, expires_at) values (?, ?, ?, ?)",
            ("work/example", SOURCE_HOLDER, 1, "2026-12-31T00:00:00+00:00"),
        )
        connection.commit()

        assert schema.binding_table_state(connection) == "unreadable"
        # A write refuses with the same class every other schema-state refusal in this module
        # raises, so the boundary reports it as a named gap rather than an unhandled error.
        connection.execute("begin immediate")
        with pytest.raises(RuntimeError, match="state_schema_binding_table_incompatible"):
            schema.initialize_state_connection(connection)

    (observation,) = lease_projection.lease_observations(database)
    assert observation.binding_unreadable is True
    assert observation.record()["holder_binding_unreadable"] is True


def test_an_authorized_rebuild_reports_the_binding_rows_it_drops(tmp_path: Path) -> None:
    """A table this release cannot read still holds rows, and the reset says how many it loses."""
    database = tmp_path / "state.sqlite"
    with closing(_canonical_connection(database)) as connection:
        connection.execute("drop table lease_bindings")
        connection.execute("create table lease_bindings (lane_ref text primary key)")
        connection.executemany(
            "insert into lease_bindings (lane_ref) values (?)",
            [("work/example",), ("work/other",)],
        )
        connection.execute(
            "insert into leases (lane_ref, holder_ref, generation, expires_at) values (?, ?, ?, ?)",
            ("work/example", SOURCE_HOLDER, 1, "2026-12-31T00:00:00+00:00"),
        )
        connection.commit()

        connection.execute("begin immediate")
        transition = schema.prepare_state_transition(connection, reset=True)

        assert (transition["state"], transition["row_count"], transition["bindings_dropped"]) == (
            "binding-rebuilt",
            1,
            2,
        )
        assert schema.binding_table_state(connection) == "readable"


def test_a_binding_table_that_allows_null_bindings_is_another_shape(tmp_path: Path) -> None:
    """The same names with a nullable binding cannot hold the row the schema writes."""
    database = tmp_path / "state.sqlite"
    with closing(_canonical_connection(database)) as connection:
        connection.execute("drop table lease_bindings")
        connection.execute(
            "create table lease_bindings ("
            "lane_ref text primary key, holder_ref text not null, "
            "generation integer not null, expires_at text not null, binding_json text)"
        )

        assert schema.binding_table_state(connection) == "unreadable"


def test_a_generated_column_behind_the_binding_five_reads_as_unreadable(tmp_path: Path) -> None:
    """`table_info` omits a generated column, so the binding table is read by `table_xinfo`."""
    database = tmp_path / "state.sqlite"
    with closing(_canonical_connection(database)) as connection:
        connection.execute("drop table lease_bindings")
        connection.execute(
            "create table lease_bindings ("
            "lane_ref text primary key, holder_ref text not null, "
            "generation integer not null, expires_at text not null, binding_json text not null, "
            "extra text generated always as ('x') virtual)"
        )
        visible = tuple(row[1] for row in connection.execute("pragma table_info(lease_bindings)"))
        every = tuple(row[1] for row in connection.execute("pragma table_xinfo(lease_bindings)"))
        assert (len(visible), len(every)) == (5, 6)

        assert schema.binding_table_state(connection) == "unreadable"


def test_a_generated_column_that_keeps_a_declared_name_still_reads_as_another_shape(
    tmp_path: Path,
) -> None:
    """A generated column with a declared name matches the four-question shape.

    Its type, notnull and pk match; only the `table_xinfo` hidden flag separates it.
    """
    database = tmp_path / "state.sqlite"
    with closing(_canonical_connection(database)) as connection:
        connection.execute("drop table lease_bindings")
        connection.execute(
            "create table lease_bindings ("
            "lane_ref text primary key, holder_ref text not null, "
            "generation integer not null, "
            "expires_at text not null generated always as ('x') virtual, "
            "binding_json text not null)"
        )
        flags = {row[1]: row[6] for row in connection.execute("pragma table_xinfo(lease_bindings)")}
        assert flags["expires_at"] == 2
        assert schema.binding_table_state(connection) == "unreadable"

        connection.execute("begin immediate")
        with pytest.raises(RuntimeError, match="state_schema_binding_table_incompatible"):
            schema.initialize_state_connection(connection)
        connection.rollback()
        connection.execute("drop table lease_bindings")
        connection.execute("drop table leases")
        connection.execute(
            "create table leases ("
            "lane_ref text primary key, holder_ref text not null, "
            "generation integer not null, "
            "expires_at text not null generated always as ('x') virtual)"
        )
        with pytest.raises(RuntimeError, match="state_schema_lease_table_definition_mismatch"):
            schema.validate_current_lease_schema(connection)


def test_holder_bindings_live_beside_the_unchanged_lease_relation(tmp_path: Path) -> None:
    """A binding table never alters `leases`, so a release that predates it reads the same state."""
    database = tmp_path / "state.sqlite"
    with closing(_canonical_connection(database)) as connection:
        assert schema.binding_table_state(connection) == "readable"
        columns = [row[1] for row in connection.execute("pragma table_xinfo(leases)")]
        assert columns == ["lane_ref", "holder_ref", "generation", "expires_at"]
    with closing(sqlite3.connect(schema.read_only_state_uri(database), uri=True)) as reader:
        assert schema.state_schema_state(reader) == "current"


def test_a_current_relation_without_a_binding_table_is_completed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A readable Lease relation is not refused for a binding table this release can create.

    The table holds no row, so creating it keeps every Lease and loses none; a second install
    then reads the relation the first one completed.
    """
    common = tmp_path / ".git"
    (common / "ethos").mkdir(parents=True)
    monkeypatch.setattr(schema, "git_common_dir", lambda _root: common.as_posix())
    database = schema.state_database(tmp_path)
    with closing(_canonical_connection(database)) as connection:
        connection.execute("drop table lease_bindings")
        connection.execute(
            "insert into leases (lane_ref, holder_ref, generation, expires_at) values (?, ?, ?, ?)",
            ("work/example", SOURCE_HOLDER, 1, "2026-12-31T00:00:00+00:00"),
        )
        connection.commit()
        assert schema.binding_table_state(connection) == "absent"
        connection.execute("begin immediate")
        transition = schema.prepare_state_transition(connection)
        assert transition == {
            "before": "current",
            "after": "current",
            "state": "binding-created",
            "row_count": 1,
            "bindings_dropped": 0,
        }
        connection.commit()
        assert schema.binding_table_state(connection) == "readable"
        assert connection.execute("select count(*) from leases").fetchone() == (1,)
        connection.execute("begin immediate")
        assert schema.prepare_state_transition(connection)["state"] == "recognized"
        connection.commit()
    assert schema.state_schema_report(tmp_path)["binding_state"] == "readable"


def test_an_authorized_transition_rebuilds_a_binding_table_of_another_shape(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The one named repair repairs: a reset rebuilds the table, and only a reset drops it.

    Without the reset the transition refuses with the gap `initialize_state_connection` raises,
    instead of recognizing a store whose every Lease write would fail. The Leases survive.
    """
    common = tmp_path / ".git"
    (common / "ethos").mkdir(parents=True)
    monkeypatch.setattr(schema, "git_common_dir", lambda _root: common.as_posix())
    database = schema.state_database(tmp_path)
    with closing(_canonical_connection(database)) as connection:
        connection.execute("drop table if exists lease_bindings")
        connection.execute("create table lease_bindings (lane_ref text primary key)")
        connection.execute(
            "insert into leases (lane_ref, holder_ref, generation, expires_at) values (?, ?, ?, ?)",
            ("work/example", SOURCE_HOLDER, 1, "2026-12-31T00:00:00+00:00"),
        )
        connection.commit()
        connection.execute("begin immediate")
        with pytest.raises(RuntimeError, match="state_schema_binding_table_incompatible"):
            schema.prepare_state_transition(connection)
        connection.rollback()
        # The refusal left the foreign table exactly as it found it, and the observation every
        # console reads still names it unreadable.
        assert schema.binding_table_state(connection) == "unreadable"
        assert schema.state_schema_report(tmp_path)["binding_state"] == "unreadable"
        connection.execute("begin immediate")
        transition = schema.prepare_state_transition(connection, reset=True)
        assert transition == {
            "before": "current",
            "after": "current",
            "state": "binding-rebuilt",
            "row_count": 1,
            "bindings_dropped": 0,
        }
        connection.commit()
        assert schema.binding_table_state(connection) == "readable"
        assert connection.execute("select count(*) from leases").fetchone() == (1,)
    assert schema.state_schema_report(tmp_path)["binding_state"] == "readable"


def test_state_transaction_waits_the_declared_lock_and_keeps_its_blocks_outcome(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every writer waits the declared lock; a returned block commits, a raised one rolls back."""
    path = tmp_path / "state" / "state.db"
    waits: list[float | None] = []
    real_connect = sqlite3.connect

    def connect(
        database: str, timeout: float | None = None, **kwargs: object
    ) -> sqlite3.Connection:
        waits.append(timeout)
        return real_connect(database, timeout=timeout, **kwargs)

    monkeypatch.setattr(schema.sqlite3, "connect", connect)
    with schema.state_transaction(path, create=True) as connection:
        connection.execute("create table sample (value integer)")
        connection.execute("insert into sample values (1)")

    def insert_and_raise(connection: sqlite3.Connection) -> None:
        connection.execute("insert into sample values (2)")
        message = "stop"
        raise RuntimeError(message)

    with pytest.raises(RuntimeError), schema.state_transaction(path) as connection:
        insert_and_raise(connection)
    with closing(real_connect(path)) as connection:
        assert connection.execute("select value from sample").fetchall() == [(1,)]
    assert waits == [seconds("lock"), seconds("lock")]


def _enter_busy_transaction(path: Path, entered: list[int]) -> None:
    """Enter the write transaction and write one row; a busy store refuses here."""
    with schema.state_transaction(path) as connection:
        entered.append(1)
        connection.execute("insert into sample values (2)")


def test_state_transaction_refuses_a_busy_store_after_its_declared_wait(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A store another writer holds refuses at the declared deadline instead of blocking."""
    path = tmp_path / "state.db"
    with closing(sqlite3.connect(path)) as seeder:
        seeder.execute("create table sample (value integer)")
        seeder.commit()
    with closing(sqlite3.connect(path)) as blocker:
        blocker.execute("begin immediate")
        blocker.execute("insert into sample values (1)")
        monkeypatch.setattr(schema, "seconds", lambda *_args, **_kwargs: 0.05)
        entered: list[int] = []
        with pytest.raises(sqlite3.OperationalError, match="locked"):
            _enter_busy_transaction(path, entered)
        blocker.rollback()
        assert entered == []


def test_a_block_that_commits_for_itself_leaves_nothing_for_the_helper(tmp_path: Path) -> None:
    """A committed block's rows survive the helper's own commit on exit."""
    path = tmp_path / "state.db"
    with schema.state_transaction(path, create=True) as connection:
        connection.execute("create table sample (value integer)")
        connection.execute("insert into sample values (1)")
        connection.commit()
    with closing(sqlite3.connect(path)) as reader:
        assert reader.execute("select value from sample").fetchall() == [(1,)]


def test_state_transaction_sets_wal_only_when_asked(tmp_path: Path) -> None:
    """The journal mode changes on request and stays the store's default otherwise."""
    with schema.state_transaction(tmp_path / "wal.db", wal=True, create=True) as connection:
        assert connection.execute("pragma journal_mode").fetchone() == ("wal",)
    with schema.state_transaction(tmp_path / "plain.db", create=True) as connection:
        assert connection.execute("pragma journal_mode").fetchone() == ("delete",)


def test_only_a_creating_writer_mints_the_store(tmp_path: Path) -> None:
    """An absent store reads as empty to every writer that does not mint it, and leaves no file."""
    path = tmp_path / "state" / "state.db"
    with schema.state_transaction(path) as connection:
        schema.initialize_state_connection(connection)
        assert connection.execute("select count(*) from leases").fetchone() == (0,)
    assert not path.parent.exists()
    path.parent.mkdir()
    with schema.state_transaction(path):
        pass
    assert not path.exists()
    with schema.state_transaction(path, create=True) as connection:
        connection.execute("create table sample (value integer)")
    with schema.state_transaction(path) as connection:
        connection.execute("insert into sample values (1)")
    with closing(sqlite3.connect(path)) as reader:
        assert reader.execute("select value from sample").fetchall() == [(1,)]


class _FailingCommit(sqlite3.Connection):
    """A connection whose own commit fails after the write it holds was made."""

    def commit(self) -> None:
        message = "disk I/O error"
        raise sqlite3.OperationalError(message)


def test_a_failed_commit_reads_uncertain_with_the_store_error_as_its_cause(tmp_path: Path) -> None:
    """The store's commit itself fails: the caller learns an unconfirmed write, not a refusal."""
    path = tmp_path / "state.db"
    with closing(sqlite3.connect(path)) as seeder:
        seeder.execute("create table sample (value integer)")
        seeder.commit()
    with closing(sqlite3.connect(path, factory=_FailingCommit)) as connection:
        connection.execute("begin immediate")
        connection.execute("insert into sample values (1)")
        with pytest.raises(CommitUncertainError) as raised:
            commit_or_uncertain(connection, "work/example")
    assert str(raised.value) == "lease_commit_uncertain:work/example"
    assert isinstance(raised.value.__cause__, sqlite3.OperationalError)
    assert error_verdict(raised.value) == "unknown"
    with closing(sqlite3.connect(path)) as reader:
        assert reader.execute("select value from sample").fetchall() == []


def test_an_uncertain_commit_error_survives_the_helpers_cleanup(tmp_path: Path) -> None:
    """The block's own error leads: rollback happens behind it and its rows are gone."""
    path = tmp_path / "state.db"
    with schema.state_transaction(path, create=True) as connection:
        connection.execute("create table sample (value integer)")
    uncertain = CommitUncertainError("work/example", sqlite3.OperationalError("disk I/O error"))

    def insert_then_raise() -> None:
        with schema.state_transaction(path) as connection:
            connection.execute("insert into sample values (1)")
            raise uncertain

    with pytest.raises(CommitUncertainError) as raised:
        insert_then_raise()
    assert raised.value is uncertain
    with closing(sqlite3.connect(path)) as reader:
        assert reader.execute("select value from sample").fetchall() == []
