"""Keep a failed handoff import's compensation honest about what it confirmed."""

import sqlite3
from contextlib import contextmanager
from contextlib import nullcontext
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from types import SimpleNamespace
from typing import TYPE_CHECKING
from typing import Any

import pytest

import ethos.adapters.mutation.lane_lifecycle.handoff.destination_cleanup as destination_cleanup
import ethos.adapters.mutation.lane_lifecycle.handoff.destination_import as destination_import
import ethos.adapters.repo.git_effects as git_effects
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_lease
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.contracts.coordination import HolderRef
from ethos.contracts.coordination import LaneLease
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.outcome import refused_gaps
from tests.support.governed_repository import git
from tests.support.governed_repository import start_adopted_candidate
from tests.support.lifecycle_cases import observe_session

if TYPE_CHECKING:
    from pathlib import Path
    from subprocess import CompletedProcess

# The same session the import surfaces beside this module declare, named here so a compensation
# test reads the holder it mints without importing another test module.
SESSION = "mine"
MINE = f"agent:claude:session:{SESSION}"


def test_a_failed_import_removes_its_carriers_between_two_short_lease_transactions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The carriers are removed while no write transaction is held; each Lease step holds one."""
    observed: list[str] = []
    depth = [0]
    transaction = destination_cleanup.state_transaction
    with transaction(tmp_path / "state" / "state.db", create=True):
        pass

    @contextmanager
    def counted(database: Path, *, wal: bool = False, create: bool = False):
        depth[0] += 1
        try:
            with transaction(database, wal=wal, create=create) as connection:
                yield connection
        finally:
            depth[0] -= 1

    monkeypatch.setattr(destination_cleanup, "state_transaction", counted)
    monkeypatch.setattr(
        destination_cleanup,
        "state_database",
        lambda _root: tmp_path / "state" / "state.db",
    )
    monkeypatch.setattr(
        destination_cleanup,
        "lease_binding",
        lambda *_args: SimpleNamespace(branch="work/example"),
    )
    monkeypatch.setattr(
        destination_cleanup,
        "expected_current_lease",
        lambda *_args, **_kwargs: observed.append(f"lease:{depth[0]}"),
    )
    monkeypatch.setattr(
        destination_cleanup,
        "revoke_lease_from_connection",
        lambda *_args, **_kwargs: observed.append(f"revoke:{depth[0]}"),
    )
    monkeypatch.setattr(
        destination_cleanup,
        "remove_import_carriers",
        lambda *_args, **_kwargs: observed.append(f"carriers:{depth[0]}"),
    )
    destination_cleanup.compensate_failed_import(
        destination=tmp_path,
        manifest={"source_lane_ref": "work/example"},
        worktree_path=tmp_path / "worktree",
        lease={},
        object_environment={},
        run_git=lambda *_args, **_kwargs: None,
        verify_destination_identity=lambda *_args, **_kwargs: None,
    )
    assert observed == ["lease:1", "carriers:0", "lease:1", "revoke:1"]


def _minted_lease(database: Path) -> dict[str, Any]:
    """Mint the one Lease a failed import would have written into its destination."""
    return acquire_lease(
        database,
        lease=LaneLease(
            lane_ref="work/example",
            holder_ref=HolderRef.parse(MINE),
            generation=1,
            expires_at=datetime.now(UTC) + timedelta(days=1),
            holder_binding=None,
        ),
    )


def test_a_failed_import_revokes_the_lease_it_minted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Compensation removes the carriers and commits the revoke: the lane reads missing."""
    database = tmp_path / "state" / "state.db"
    lease = _minted_lease(database)
    removed: list[Path] = []
    monkeypatch.setattr(destination_cleanup, "state_database", lambda _root: database)
    monkeypatch.setattr(
        destination_cleanup,
        "remove_import_carriers",
        lambda *_args, **_kwargs: removed.append(tmp_path),
    )
    destination_cleanup.compensate_failed_import(
        destination=tmp_path,
        manifest={"source_lane_ref": "work/example"},
        worktree_path=tmp_path / "worktree",
        lease=lease,
        object_environment={},
        run_git=lambda *_args, **_kwargs: None,
        verify_destination_identity=lambda *_args, **_kwargs: None,
    )
    assert removed == [tmp_path]
    assert observe_lease(database, "work/example").state == "missing"


def test_a_lease_already_gone_leaves_nothing_behind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A row the removal already dropped is the compensation's goal state, not a leftover."""
    database = tmp_path / "state" / "state.db"
    lease = _minted_lease(database)

    def removal_revokes(*_args: object, **_kwargs: object) -> None:
        revoke_lease(
            database,
            request=LeaseOperationRequest(
                operation="revoke",
                branch="work/example",
                holder_ref=MINE,
                generation=1,
                expires_at=str(lease["expires_at"]),
                apply=True,
            ),
        )

    monkeypatch.setattr(destination_cleanup, "state_database", lambda _root: database)
    monkeypatch.setattr(destination_cleanup, "remove_import_carriers", removal_revokes)
    destination_cleanup.compensate_failed_import(
        destination=tmp_path,
        manifest={"source_lane_ref": "work/example"},
        worktree_path=tmp_path / "worktree",
        lease=lease,
        object_environment={},
        run_git=lambda *_args, **_kwargs: None,
        verify_destination_identity=lambda *_args, **_kwargs: None,
    )
    assert observe_lease(database, "work/example").state == "missing"


def test_a_different_lease_on_the_branch_is_still_named_left_behind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A Lease the compensation did not mint stays visible: gone is the goal, replaced is not."""
    database = tmp_path / "state" / "state.db"
    lease = _minted_lease(database)

    def removal_replaces(*_args: object, **_kwargs: object) -> None:
        revoke_lease(
            database,
            request=LeaseOperationRequest(
                operation="revoke",
                branch="work/example",
                holder_ref=MINE,
                generation=1,
                expires_at=str(lease["expires_at"]),
                apply=True,
            ),
        )
        acquire_lease(
            database,
            lease=LaneLease(
                lane_ref="work/example",
                holder_ref=HolderRef.parse(MINE),
                generation=1,
                expires_at=datetime.now(UTC) + timedelta(days=2),
                holder_binding=None,
            ),
        )

    monkeypatch.setattr(destination_cleanup, "state_database", lambda _root: database)
    monkeypatch.setattr(destination_cleanup, "remove_import_carriers", removal_replaces)
    with pytest.raises(ValueError, match=r"^handoff_import_lease_left_behind$") as raised:
        destination_cleanup.compensate_failed_import(
            destination=tmp_path,
            manifest={"source_lane_ref": "work/example"},
            worktree_path=tmp_path / "worktree",
            lease=lease,
            object_environment={},
            run_git=lambda *_args, **_kwargs: None,
            verify_destination_identity=lambda *_args, **_kwargs: None,
        )
    assert (raised.value.outcome.verdict, raised.value.outcome.gaps) == (
        "block",
        ("handoff_import_lease_left_behind", "lease_generation_stale:work/example"),
    )


def _compensate(tmp_path: Path, lease: dict[str, Any]) -> None:
    destination_cleanup.compensate_failed_import(
        destination=tmp_path,
        manifest={"source_lane_ref": "work/example"},
        worktree_path=tmp_path / "worktree",
        lease=lease,
        object_environment={},
        run_git=lambda *_args, **_kwargs: None,
        verify_destination_identity=lambda *_args, **_kwargs: None,
    )


def test_an_unconfirmed_revoke_is_an_unknown_refusal_of_its_own(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The compensation itself says unknown; it does not lean on its caller's reduction."""
    database = tmp_path / "state" / "state.db"
    lease = _minted_lease(database)

    def unconfirmed(_connection: object, lane: str) -> None:
        raise CommitUncertainError(lane, sqlite3.OperationalError("disk I/O error"))

    monkeypatch.setattr(destination_cleanup, "state_database", lambda _root: database)
    monkeypatch.setattr(destination_cleanup, "remove_import_carriers", lambda *_a, **_k: None)
    monkeypatch.setattr(destination_cleanup, "commit_or_uncertain", unconfirmed)
    with pytest.raises(ValueError, match=r"^lease_commit_uncertain:work/example$") as raised:
        _compensate(tmp_path, lease)
    assert raised.value.outcome.verdict == "unknown"


def test_a_registered_runtime_error_before_the_removal_stays_a_refusal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A store fault raised as `RuntimeError` keeps its code and cannot escape the import."""
    database = tmp_path / "state" / "state.db"
    lease = _minted_lease(database)
    removed: list[Path] = []

    def schema_fault(*_args: object, **_kwargs: object) -> None:
        message = "state_schema_lease_trigger_present"
        raise RuntimeError(message)

    monkeypatch.setattr(destination_cleanup, "state_database", lambda _root: database)
    monkeypatch.setattr(destination_cleanup, "expected_current_lease", schema_fault)
    monkeypatch.setattr(
        destination_cleanup,
        "remove_import_carriers",
        lambda *_a, **_k: removed.append(tmp_path),
    )
    with pytest.raises(ValueError, match=r"^state_schema_lease_trigger_present$") as raised:
        _compensate(tmp_path, lease)
    assert (raised.value.outcome.verdict, removed) == ("block", [])


def test_an_unconfirmed_revoke_follows_the_import_failure_and_reads_unknown(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The real compensation meets an unconfirmed revoke: the import's failure still leads.

    `CommitUncertainError` is a `RuntimeError`; before it became an `unknown` refusal it passed the
    import's `except ValueError` and replaced the import's own failure.
    """
    destination, _candidate = start_adopted_candidate(tmp_path / "repo")
    observe_session(monkeypatch, SESSION)
    monkeypatch.setenv("ETHOS_ACTOR", MINE)
    real_run_git = git_effects.run_git

    def refuse_ref_update(root: Path, *args: str, **kwargs: Any) -> CompletedProcess[Any]:
        if args[:2] == ("update-ref", "--stdin"):
            message = "import_ref_failed"
            raise ValueError(message)
        return real_run_git(root, *args, **kwargs)

    def unconfirmed(_connection: object, lane: str) -> None:
        raise CommitUncertainError(lane, sqlite3.OperationalError("disk I/O error"))

    monkeypatch.setattr(destination_import, "import_objects", lambda *_a: nullcontext(({}, [])))
    monkeypatch.setattr(git_effects, "run_git", refuse_ref_update)
    monkeypatch.setattr(destination_cleanup, "remove_import_carriers", lambda *_a, **_k: None)
    monkeypatch.setattr(destination_cleanup, "commit_or_uncertain", unconfirmed)
    with pytest.raises(ValueError, match=r"^import_ref_failed$") as failure:
        destination_import.apply_handoff_import(
            destination=destination,
            package=tmp_path / "package",
            manifest={
                "source_lane_ref": "work/example",
                "source_head": git(destination, "rev-parse", "HEAD"),
            },
            target_holder_ref=MINE,
        )
    assert refused_gaps(failure.value) == (
        "import_ref_failed",
        "lease_commit_uncertain:work/example",
    )
    assert failure.value.outcome.verdict == "unknown"
