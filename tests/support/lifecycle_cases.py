"""Shared state constructors for lifecycle contract matrices."""

import os
import sqlite3
from dataclasses import astuple
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from typing import TYPE_CHECKING
from typing import override

from ethos.adapters.holder_identity import SESSION_MARKERS
from ethos.adapters.holder_identity import ProcessEntry
from ethos.adapters.holder_identity import minted_binding
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.lease.lifecycle.transitions import (
    replace_exact_lease_from_connection,
)
from ethos.adapters.store.state.lease.projection import LeaseRow
from ethos.adapters.store.state.lease.projection import binding_json
from ethos.adapters.store.state.lease.projection import observe_lease_from_connection
from ethos.adapters.store.state.lease.projection import observe_lease_row
from ethos.contracts.coordination import HolderBinding
from ethos.contracts.coordination import LaneLease
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.coordination import LeaseTakeoverRequest
from tests.support.semantic import attestation_fixture

if TYPE_CHECKING:
    from collections.abc import Callable

    import pytest

    from ethos.adapters.store.state.lease.projection import LeaseObservation

OBSERVED_STARTED = "Fri Dec 11 20:55:00 2026"
# The identity a case takes over to and acts as; a test that needs it for an assertion imports it.
CASE_TARGET = "agent:test:case:target"
# A binding that a Claude session minted; the tests that read it compare its runtime and session.
BINDING = HolderBinding(
    runtime="claude",
    session_id="local_test",
    control_pid=4242,
    control_started_at=OBSERVED_STARTED,
    recorded_at=datetime.now(UTC),
)


def observe_session(monkeypatch: pytest.MonkeyPatch, session_id: str | None) -> None:
    """Fix the caller's lineage: below a Claude ancestor naming `session_id`, or below none."""
    me = os.getpid()
    # Without a session the caller's parent is the root, so the walk reads every step and ends.
    parent = ProcessEntry(
        pid=me, parent=90 if session_id else 1, started=OBSERVED_STARTED, name="zsh"
    )
    marker = {SESSION_MARKERS["claude"]: session_id} if session_id else {}
    runtime = ProcessEntry(
        pid=90, parent=1, started=OBSERVED_STARTED, name="claude", markers=marker
    )
    lineage = {me: parent, 90: runtime} if session_id else {me: parent}
    monkeypatch.setattr(
        "ethos.adapters.holder_identity.native_lineage",
        lambda _start=None, **_options: lineage,
    )


def assert_public_decision(
    report: dict[str, object],
    *,
    verdict: str,
    state: str | None = None,
    gaps: list[str] | None = None,
) -> None:
    """Assert the stable public decision envelope without duplicating projections."""
    assert report["verdict"] == verdict
    assert "ok" not in report
    mutation = report.get("mutation")
    if isinstance(mutation, dict):
        decision = mutation.get("decision")
        if isinstance(decision, dict):
            assert decision["verdict"] == verdict
    if state is not None:
        assert report["state"] == state
    if gaps is not None:
        assert report["required_gaps"] == gaps


def strict_lease(
    *, branch: str = "work/example", holder: str = "agent:test:case:holder", **updates: object
) -> LaneLease:
    now = datetime.now(UTC)
    values: dict[str, object] = {
        "lane_ref": branch,
        "holder_ref": holder,
        "generation": 1,
        "expires_at": now + timedelta(days=1),
        **updates,
    }
    if "holder_binding" not in values:
        # As `lane start` does: the creating process's binding, none where no lineage carries one.
        values["holder_binding"] = minted_binding()
    return LaneLease.model_validate(values)


def bound_observation(
    *,
    branch: str,
    holder: str,
    session_id: str,
    observed_at: datetime | None = None,
    **updates: object,
) -> LeaseObservation:
    """Return what the store's read model makes of one Lease row bound to a Claude session."""
    binding = HolderBinding(
        runtime="claude",
        session_id=session_id,
        control_pid=90,
        control_started_at=OBSERVED_STARTED,
        recorded_at=datetime.now(UTC),
    )
    lease = strict_lease(branch=branch, holder=holder, holder_binding=binding, **updates)
    row = LeaseRow(
        lane_ref=branch,
        holder_ref=holder,
        generation=lease.generation,
        expires_at=lease.expires_at.isoformat(),
        holder_binding_json=binding_json(binding) or "",
    )
    # The read model takes the row as the store selects it, in `LeaseRow`'s field order.
    return observe_lease_row(astuple(row), observed_at=observed_at)


def replace_lease(
    connection: sqlite3.Connection,
    lane_ref: str,
    update: Callable[[LaneLease], dict[str, object]],
) -> None:
    """Replace one Lease through the store's exact swap, as another mint would.

    The store records the replacement's binding for its generation, so the Lease and its binding
    never disagree, whatever field the case changes.
    """
    observed = observe_lease_from_connection(connection, lane_ref)
    if observed.row is None or observed.lease is None:
        message = f"replace_lease_unreadable:{lane_ref}"
        raise AssertionError(message)
    replace_exact_lease_from_connection(
        connection,
        current=observed.row,
        replacement=observed.lease.model_copy(update=update(observed.lease)),
    )


def expire_lease(connection: sqlite3.Connection, lane_ref: str, *, seconds_ago: int = 1) -> None:
    """Move one Lease's expiry into the past through the store's exact swap, its binding with it."""
    expired_at = datetime.now(UTC) - timedelta(seconds=seconds_ago)
    replace_lease(connection, lane_ref, lambda _lease: {"expires_at": expired_at})


def advance_generation(connection: sqlite3.Connection, lane_ref: str | None = None) -> None:
    """Move a Lease one generation on, keeping its binding.

    A test that simulates foreign authority drift must not also make the Lease unbound, or the
    binding check answers before the generation check the test means to exercise.
    """
    lanes = (
        [lane_ref]
        if lane_ref
        else [str(row[0]) for row in connection.execute("select lane_ref from leases")]
    )
    for lane in lanes:
        replace_lease(connection, lane, lambda lease: {"generation": lease.generation + 1})


def takeover_request(
    lease: dict[str, object], *, target: str, apply: bool = True, **updates: object
) -> LeaseTakeoverRequest:
    """Request a reviewer-authorized takeover of `lease`, whose source is lost, to `target`."""
    expected = {
        **{key: lease[key] for key in ("holder_ref", "generation", "expires_at")},
        "branch": lease["lane_ref"],
        "target_holder_ref": target,
        "source_state": "source_lost",
    }
    authorization = attestation_fixture(
        predicate="lane-resolution:takeover",
        verifier="maintainer:test:case:reviewer",
        subject=f"git:branch:{lease['lane_ref']}",
        issued_at=datetime.now(UTC),
        payload_kind="authorization:lane-takeover",
        payload_body={"authorization": expected},
        evidence_refs=("evidence:test:takeover",),
    )
    request = {key: value for key, value in expected.items() if key != "holder_ref"}
    return LeaseTakeoverRequest.model_validate(
        {
            **request,
            "source_holder_ref": lease["holder_ref"],
            "authorization": authorization,
            "apply": apply,
            **updates,
        }
    )


def case_takeover(
    lease: dict[str, object], *, apply: bool = True, **updates: object
) -> LeaseTakeoverRequest:
    """Request a takeover of `lease` to the test case's own target identity."""
    return takeover_request(lease, target=CASE_TARGET, apply=apply, **updates)


def operation_request(
    lease: dict[str, object], operation: str = "renew", **updates: object
) -> LeaseOperationRequest:
    """Request one exact four-coordinate operation over a projected Lease, applying it."""
    return LeaseOperationRequest.model_validate(
        {
            "operation": operation,
            "branch": lease["lane_ref"],
            **{key: lease[key] for key in ("holder_ref", "generation", "expires_at")},
            "apply": True,
            **updates,
        }
    )


def refuse_store_write(*_args: object, **_kwargs: object) -> None:
    """Refuse a store write as a locked database does; its message carries the store's path."""
    message = "database is locked: /private/state.sqlite"
    raise sqlite3.OperationalError(message)


class FailedCommitConnection(sqlite3.Connection):
    """A connection whose commit fails, as a store that cannot confirm the write does."""

    @override
    def commit(self) -> None:
        message = "disk I/O error"
        raise sqlite3.OperationalError(message)


def uncertain_commit(_connection: object, lane_ref: str) -> None:
    """Stand in for `commit_or_uncertain` when the store cannot confirm the write it was given."""
    raise CommitUncertainError(lane_ref, sqlite3.OperationalError("disk I/O error"))


def migration_required(_database: object, _branch: str) -> LeaseObservation:
    """Raise what the store raises when its schema needs a migration the caller cannot do."""
    message = "state_schema_lease_index_present"
    raise RuntimeError(message)


def break_commit(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every connection's commit fail, as a store that cannot confirm the write does."""
    connect = sqlite3.connect
    monkeypatch.setattr(
        sqlite3,
        "connect",
        lambda *args, **options: connect(*args, factory=FailedCommitConnection, **options),
    )


def assert_commit_uncertain_report(
    report: dict[str, object], *, branch: str = "work/example"
) -> None:
    """Assert an unconfirmable commit reads unknown, with the store's condition beside it."""
    assert_public_decision(
        report,
        verdict="unknown",
        state="blocked",
        gaps=[f"lease_commit_uncertain:{branch}"],
    )
    assert report["diagnostics"] == [{"kind": "store_unavailable", "message": "OperationalError"}]
