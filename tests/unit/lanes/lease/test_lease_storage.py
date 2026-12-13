"""Minimal exact-CAS coverage for the four-field Lane Lease relation."""

import sqlite3
from contextlib import closing
from datetime import UTC
from datetime import datetime
from datetime import timedelta

import pytest

import ethos.adapters.holder_identity as holder_identity
import ethos.adapters.mutation.lane_lifecycle.lease.operation as lease_operation
import ethos.adapters.mutation.lane_lifecycle.lease.takeover as lease_takeover
import ethos.adapters.store.state.lease.lifecycle.transitions as lease_storage
import ethos.adapters.store.state.lease.projection as lease_projection
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import record_binding
from ethos.adapters.store.state.schema import initialize_state_connection
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.coordination import LeaseTakeoverRequest
from tests.support.governed_repository import git
from tests.support.governed_repository import init_repo_with_candidate
from tests.support.lifecycle_cases import BINDING
from tests.support.lifecycle_cases import observe_session
from tests.support.lifecycle_cases import strict_lease
from tests.support.lifecycle_cases import takeover_request

SOURCE = "agent:test:case:source"
TARGET = "agent:test:case:target"


def _operation(
    lease: dict[str, object], operation: str = "renew", **updates: object
) -> LeaseOperationRequest:
    return LeaseOperationRequest.model_validate(
        {
            "operation": operation,
            "branch": lease["lane_ref"],
            **{key: lease[key] for key in ("holder_ref", "generation", "expires_at")},
            "apply": True,
            **updates,
        }
    )


def _takeover(lease: dict[str, object], **options: object) -> LeaseTakeoverRequest:
    return takeover_request(lease, target=TARGET, **options)


@pytest.mark.parametrize(
    ("field", "value"),
    [("holder_ref", TARGET), ("generation", 2), ("expires_at", "2026-08-29T00:00:00+00:00")],
)
@pytest.mark.parametrize("effect", [lease_storage.apply_lease_operation, revoke_lease])
def test_stale_coordinate_rejects_without_mutation(
    tmp_path, field: str, value: object, effect
) -> None:
    database = tmp_path / "state.sqlite"
    acquired = lease_storage.acquire_lease(database, lease=strict_lease(holder=SOURCE))

    with pytest.raises(ValueError, match="lease_generation_stale:work/example"):
        effect(database, request=_operation(acquired).model_copy(update={field: value}))

    assert lease_projection.observe_lease(database, "work/example").record() == acquired


def test_storage_rejects_conflicting_nonapplying_or_unknown_operations(tmp_path) -> None:
    database = tmp_path / "state.sqlite"
    lease = strict_lease(holder=SOURCE)
    acquired = lease_storage.acquire_lease(database, lease=lease)
    with pytest.raises(ValueError, match="lane_lease_conflict:work/example"):
        lease_storage.acquire_lease(database, lease=lease)

    for request, gap in (
        (_operation(acquired, "unknown"), "lease_operation_unknown:unknown"),
        (_operation(acquired, "resume"), "lease_not_expired:work/example"),
        (_operation(acquired).model_copy(update={"apply": False}), "lease_apply_required:renew"),
    ):
        with pytest.raises(ValueError, match=gap):
            lease_storage.apply_lease_operation(database, request=request)
    with pytest.raises(ValueError, match="lease_apply_required:takeover"):
        lease_storage.takeover_lease(database, request=_takeover(acquired, apply=False))
    assert lease_projection.observe_lease(database, "work/example").record() == acquired


def test_storage_observation_and_exact_cas_fail_closed(tmp_path) -> None:
    lease = strict_lease(holder=SOURCE)
    request = _operation(lease.to_payload())
    assert (
        lease_projection.observe_lease(tmp_path / "missing.sqlite", "work/missing").state
        == "missing"
    )
    assert lease_projection.lease_observations(tmp_path / "missing.sqlite") == []
    with pytest.raises(ValueError, match="work_lane_missing_lease:work/example"):
        lease_storage.apply_lease_operation(tmp_path / "missing.sqlite", request=request)

    unknown = tmp_path / "unknown.sqlite"
    with closing(sqlite3.connect(unknown)) as connection, connection:
        assert lease_projection.observe_lease(unknown, "work/example").record() == {
            "subject": "work/example",
            "lease_state": "missing",
        }
        assert lease_projection.lease_rows(unknown) == []
        connection.execute("begin immediate")
        initialize_state_connection(connection)
        connection.execute(
            "insert into leases(lane_ref, holder_ref, generation, expires_at) values (?, ?, ?, ?)",
            ("work/example", SOURCE, 1, "not-a-time"),
        )
    assert lease_projection.observe_lease(unknown, "work/example").state == "unknown"
    assert lease_projection.observe_lease(unknown, "work/example").record()["error"]
    with pytest.raises(ValueError, match="lease_unknown:work/example"):
        lease_projection.lease_record(("work/example", SOURCE, 1, "not-a-time"))
    with pytest.raises(ValueError, match="lease_unknown:work/example"):
        lease_storage.apply_lease_operation(
            unknown, request=request.model_copy(update={"expires_at": "not-a-time"})
        )

    expired = tmp_path / "expired.sqlite"
    expired_record = lease_storage.acquire_lease(
        expired,
        lease=strict_lease(holder=SOURCE, expires_at=datetime.now(UTC) - timedelta(seconds=1)),
    )
    with pytest.raises(ValueError, match="lease_expired:work/example"):
        lease_storage.apply_lease_operation(expired, request=_operation(expired_record))
    resumed = lease_storage.apply_lease_operation(
        expired, request=_operation(expired_record, "resume")
    )
    assert (resumed["generation"], resumed["holder_ref"]) == (2, SOURCE)

    now = datetime.now(UTC)
    for branch, expires in (("valid", now + timedelta(days=1)), ("expired", now)):
        lease_storage.acquire_lease(
            unknown, lease=strict_lease(branch=f"work/{branch}", expires_at=expires)
        )
    observations = lease_projection.lease_observations(unknown, observed_at=now)
    assert [(item.subject, item.state) for item in observations] == [
        ("work/example", "unknown"),
        ("work/expired", "expired"),
        ("work/valid", "valid"),
    ]

    database = tmp_path / "cas.sqlite"
    lease_storage.acquire_lease(database, lease=lease)
    current = lease_projection.observe_lease(database, "work/example").row
    assert current is not None
    with closing(sqlite3.connect(database)) as connection, connection:
        with pytest.raises(ValueError, match="lease_reissue_identity_mismatch:work/example"):
            lease_storage.replace_exact_lease_from_connection(
                connection,
                current=current,
                replacement=strict_lease(branch="work/other", holder=SOURCE),
            )
        connection.execute("delete from leases where lane_ref = ?", ("work/example",))
        with pytest.raises(ValueError, match="lease_generation_stale:work/example"):
            lease_storage.replace_exact_lease_from_connection(
                connection, current=current, replacement=strict_lease(holder=SOURCE, generation=2)
            )


@pytest.mark.parametrize(
    ("value", "expected"), [(True, 0), (7, 7), ("8", 8), ("bad", 0), (None, 0)]
)
def test_generation_projection_preserves_integer_or_rejects_unknown(value, expected):
    assert lease_projection.integer_value(value) == expected


@pytest.fixture
def lease_context(tmp_path, monkeypatch):
    """Exercise repository observations and Lease mutations against one real linked lane."""
    repo, _candidate = init_repo_with_candidate(tmp_path)
    root = tmp_path / "owned"
    git(repo, "worktree", "add", "-b", "work/example", str(root), "dev")
    database = state_database(root)
    # The Lease binds the session BINDING names, and the caller is that session.
    observe_session(monkeypatch, BINDING.session_id)
    acquired = lease_storage.acquire_lease(
        database, lease=strict_lease(holder=SOURCE, holder_binding=BINDING)
    )
    monkeypatch.setenv("ETHOS_ACTOR", SOURCE)
    for module in (lease_operation, lease_takeover):
        monkeypatch.setattr(module, "minted_binding", lambda: BINDING)
    return root, database, acquired


@pytest.mark.parametrize("takeover", [False, True], ids=["renew", "takeover"])
@pytest.mark.parametrize("error", [sqlite3.OperationalError("locked"), ValueError("stale")])
def test_public_lease_storage_failure_preserves_generation(
    lease_context, monkeypatch, takeover, error
):
    root, database, acquired = lease_context
    request = _takeover(acquired) if takeover else _operation(acquired)
    module = lease_takeover if takeover else lease_operation
    if isinstance(request, LeaseTakeoverRequest):
        monkeypatch.setenv("ETHOS_ACTOR", TARGET)
        record_attestations(root, (request.authorization,))
    before = read_attestation_set(root)

    def reject(*_args, **_kwargs):
        raise error

    monkeypatch.setattr(module, "takeover_lease" if takeover else "apply_lease_operation", reject)
    report = (
        lease_takeover.execute_lease_takeover(root=root, request=request)
        if isinstance(request, LeaseTakeoverRequest)
        else lease_operation.execute_lease_operation(root=root, request=request)
    )
    assert (report["verdict"], report["required_gaps"], report["lease"]) == (
        "block",
        [str(error)],
        {},
    )
    assert lease_projection.observe_lease(database, "work/example").record() == acquired
    assert read_attestation_set(root) == before


@pytest.mark.parametrize("operation", ["renew", "transfer"])
def test_public_lease_operation_projects_and_applies_exact_four_coordinate_cas(
    lease_context, operation
):
    root, _database, acquired = lease_context
    request = _operation(
        acquired, operation, target_holder_ref=TARGET if operation == "transfer" else ""
    )
    planned = lease_operation.execute_lease_operation(
        root=root, request=request.model_copy(update={"apply": False})
    )
    applied = lease_operation.execute_lease_operation(root=root, request=request)
    lease, mutation = applied["lease"], applied["mutation"]
    assert isinstance(lease, dict)
    assert isinstance(mutation, dict)
    assert (planned["verdict"], planned["state"], planned["lease"]) == ("pass", "planned", {})
    assert (applied["verdict"], applied["state"]) == (
        "pass",
        "transferred" if operation == "transfer" else "renewed",
    )
    assert lease["generation"] == 2
    assert lease["holder_ref"] == (TARGET if operation == "transfer" else SOURCE)
    coordinates = {"subject", "lease_state", "lane_ref", "holder_ref", "generation", "expires_at"}
    # A renew mints the running process's generation; a transfer mints the target's, whose
    # binding the source cannot observe, so that generation stays unbound until it re-anchors.
    assert set(lease) == (
        coordinates if operation == "transfer" else coordinates | {"holder_binding"}
    )
    if operation == "renew":
        assert lease["holder_binding"] == BINDING.model_dump(mode="json")
    assert mutation["decision"]["decision_basis"]["enforcement_boundary"] == (
        "local_sqlite_compare_and_swap"
    )


def test_a_takeover_refuses_a_ref_that_contradicts_the_observed_session(
    lease_context, monkeypatch
) -> None:
    root, database, acquired = lease_context
    gap = f"lease_holder_ref_contradicts_derived_identity:{TARGET}"
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    request = _takeover(acquired)
    record_attestations(root, (request.authorization,))
    monkeypatch.setattr(lease_takeover, "self_identity_gaps", lambda _ref, _branch: (gap,))
    report = lease_takeover.execute_lease_takeover(root=root, request=request)
    assert report["verdict"] == "block"
    assert gap in report["required_gaps"]
    assert lease_projection.observe_lease(database, "work/example").record() == acquired


@pytest.mark.parametrize(
    ("session", "gap"),
    [
        (None, "lease_binding_missing:work/example"),
        ("local_other", "lease_binding_mismatch:work/example"),
        ("local_real", ""),
    ],
)
def test_a_renew_admits_only_the_session_its_lease_binds(
    lease_context, monkeypatch, session, gap
) -> None:
    root, database, acquired = lease_context
    observe_session(monkeypatch, "local_real")
    # The renew mints from the observed lineage itself, not the fixture's fixed binding.
    monkeypatch.setattr(lease_operation, "minted_binding", holder_identity.minted_binding)
    binding = BINDING.model_copy(update={"session_id": session}) if session else None
    with closing(sqlite3.connect(database)) as connection:
        # Replace the fixture's own binding with the case's: none, another session's, or ours.
        lease = lease_projection.observe_lease_from_connection(connection, "work/example").lease
        assert lease is not None
        record_binding(connection, lease, binding)
        connection.commit()
    before = lease_projection.observe_lease(database, "work/example").record()
    report = lease_operation.execute_lease_operation(root=root, request=_operation(acquired))
    # A pre-change Lease and another session's Lease are refused alike, with nothing written.
    assert report["required_gaps"] == ([gap] if gap else [])
    after = lease_projection.observe_lease(database, "work/example").record()
    if gap:
        assert after == before
    else:
        minted = after["holder_binding"]
        assert (minted["session_id"], minted["control_pid"]) == ("local_real", 90)


def test_a_renew_without_an_observed_session_keeps_the_generations_binding(
    lease_context, monkeypatch
) -> None:
    """The holder's detached run renews its own Lease and leaves the binding where it was."""
    root, _database, acquired = lease_context
    observe_session(monkeypatch, None)
    monkeypatch.setattr(lease_operation, "minted_binding", lambda: None)
    renewed = lease_operation.execute_lease_operation(root=root, request=_operation(acquired))
    assert renewed["required_gaps"] == []
    assert renewed["lease"]["generation"] == 2
    assert renewed["lease"]["holder_binding"] == BINDING.model_dump(mode="json")


@pytest.mark.parametrize(
    ("rewrite", "value"),
    [
        ("update leases set holder_ref = ? where lane_ref = ?", TARGET),
        ("update leases set expires_at = ? where lane_ref = ?", "2999-01-01T00:00:00+00:00"),
    ],
)
def test_a_binding_left_for_another_lease_never_attaches(lease_context, rewrite, value) -> None:
    """A Lease rewritten for another holder or expiry reads as unbound, not as the earlier one."""
    _root, database, acquired = lease_context
    with closing(sqlite3.connect(database)) as connection:
        connection.execute(rewrite, (value, acquired["lane_ref"]))
        connection.commit()
    observed = lease_projection.observe_lease(database, "work/example")
    assert observed.lease is not None
    assert observed.lease.holder_binding is None


@pytest.mark.parametrize(("session", "recognized"), [("local_test", True), ("local_other", False)])
def test_a_generation_is_recognised_only_by_the_session_it_binds(
    lease_context, session, recognized
) -> None:
    _root, database, _acquired = lease_context
    lease = lease_projection.observe_lease(database, "work/example").lease
    assert lease is not None
    incoming = lease.model_copy(
        update={"holder_binding": BINDING.model_copy(update={"session_id": session})}
    )
    if recognized:
        _result, seen = lease_storage.acquire_or_recognize_lease(
            database, lease=incoming, recheck=lambda: None
        )
        assert seen is True
    else:
        with pytest.raises(ValueError, match="lease_binding_mismatch:work/example"):
            lease_storage.acquire_or_recognize_lease(database, lease=incoming, recheck=lambda: None)


def test_a_bound_lease_reads_back_its_holder_binding(lease_context) -> None:
    _root, database, acquired = lease_context
    assert acquired["holder_binding"] == BINDING.model_dump(mode="json")
    observed = lease_projection.observe_lease(database, "work/example")
    assert observed.state == "valid"
    assert observed.lease is not None
    assert observed.lease.holder_binding == BINDING


def test_an_unreadable_holder_binding_reads_as_unbound(lease_context) -> None:
    root, database, acquired = lease_context
    with closing(sqlite3.connect(database)) as connection:
        connection.execute(
            "update lease_bindings set binding_json = ? where lane_ref = ?",
            ('{"runtime": ""}', acquired["lane_ref"]),
        )
        connection.commit()

    # The Lease itself still reads; only the binding that names no session is set aside, and the
    # record says a row exists, so no session recognises the generation as its own.
    observed = lease_projection.observe_lease(database, acquired["lane_ref"])
    assert observed.state == "valid"
    assert observed.lease is not None
    assert observed.lease.holder_binding is None
    assert observed.record()["holder_binding_unreadable"] is True
    with pytest.raises(ValueError, match="lease_binding_missing:work/example"):
        lease_storage.acquire_or_recognize_lease(
            database,
            lease=observed.lease.model_copy(update={"holder_binding": BINDING}),
            recheck=lambda: None,
        )
    # A write by the session the binding named finds it missing, and nothing is written.
    report = lease_operation.execute_lease_operation(root=root, request=_operation(acquired))
    assert report["required_gaps"] == ["lease_binding_missing:work/example"]
    assert lease_projection.observe_lease(database, "work/example").record() == observed.record()


def test_the_lease_decision_reports_the_identity_basis(lease_context, monkeypatch) -> None:
    root, _database, acquired = lease_context
    request = _operation(acquired).model_copy(update={"apply": False})
    for basis in ("derived", "declared"):
        monkeypatch.setattr(lease_operation, "identity_basis", lambda value=basis: value)
        decided = lease_operation.execute_lease_operation(root=root, request=request)
        decision = decided["mutation"]["decision"]
        assert decision["decision_basis"]["identity_basis"] == basis
        # A declared basis keeps the decision at the lease row's own boundary: no identity
        # enforcement is claimed on top of the state comparison.
        assert decision["decision_basis"]["enforcement_boundary"] == (
            "local_sqlite_compare_and_swap"
        )


@pytest.mark.parametrize(
    ("operation", "changes", "gap"),
    [
        ("unknown", {}, "lease_operation_unknown:unknown"),
        ("renew", {"status": {"role": "accepted_root"}}, "work_lane_required"),
        ("renew", {"status": {"branch": "work/other"}}, "lane_branch_mismatch"),
        ("renew", {"lease": "missing"}, "work_lane_missing_lease:work/example"),
        ("renew", {"lease": "unknown"}, "work_lane_lease_unknown:work/example"),
        ("resume", {}, "lease_not_expired:work/example"),
        ("renew", {"request": {"generation": 2}}, "lease_generation_stale:work/example"),
        ("renew", {"actor": TARGET}, "lease_holder_mismatch:work/example"),
        ("transfer", {}, "target_holder_ref_required"),
        ("resume", {"request": {"contrary_decision": True}}, "lease_resume_blocked_by_decision"),
    ],
)
def test_public_lease_operation_fails_closed_with_one_precise_reason(
    lease_context, monkeypatch, operation, changes, gap
):
    root, _database, acquired = lease_context
    if status := changes.get("status"):
        monkeypatch.setattr(
            lease_operation,
            "workspace_status",
            lambda _root: {"role": "work_lane", "branch": "work/example", **status},
        )
    if lease := changes.get("lease"):
        monkeypatch.setattr(
            lease_operation,
            "leases_by_branch",
            lambda _root: {"work/example": {**acquired, "lease_state": lease}},
        )
    monkeypatch.setenv("ETHOS_ACTOR", changes.get("actor", SOURCE))
    request = _operation(acquired, operation).model_copy(update=changes.get("request", {}))
    report = lease_operation.execute_lease_operation(root=root, request=request)
    assert report["verdict"] == ("unknown" if changes.get("lease") == "unknown" else "block")
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert gap in gaps
    assert report["lease"] == {}


def test_a_takeover_refuses_to_replace_a_binding_it_cannot_read(lease_context, monkeypatch):
    """A generation whose binding cannot be read is bound: a caller that cannot bind may not replace it."""
    root, database, acquired = lease_context
    request = _takeover(acquired)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    record_attestations(root, (request.authorization,))
    with closing(sqlite3.connect(database)) as connection:
        connection.execute(
            "update lease_bindings set binding_json = ? where lane_ref = ?",
            ("not-a-binding", "work/example"),
        )
        connection.commit()
    monkeypatch.setattr(lease_takeover, "minted_binding", lambda: None)

    report = lease_takeover.execute_lease_takeover(root=root, request=request)

    assert (report["verdict"], report["required_gaps"]) == (
        "block",
        ["lease_binding_unavailable:work/example"],
    )
    observed = lease_projection.observe_lease(database, "work/example")
    assert observed.row is not None and observed.row.holder_ref == SOURCE
    assert observed.binding_unreadable is True


def test_a_takeover_names_an_unknown_lease_before_its_generation_drift(lease_context, monkeypatch):
    """The shared Lease vocabulary names the unknown state, and a definite drift still blocks."""
    root, database, acquired = lease_context
    request = _takeover(acquired)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    record_attestations(root, (request.authorization,))
    with closing(sqlite3.connect(database)) as connection:
        connection.execute(
            "update leases set expires_at = ? where lane_ref = ?",
            ("not-a-timestamp", "work/example"),
        )
        connection.commit()

    report = lease_takeover.execute_lease_takeover(root=root, request=request)

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [
        "work_lane_lease_unknown:work/example",
        "lease_takeover_generation_drift",
    ]


def test_a_replay_of_an_applied_takeover_is_recognised_without_minting(lease_context, monkeypatch):
    """A recognised replay replaces nothing, so a caller that cannot mint still recognises it."""
    root, database, acquired = lease_context
    request = _takeover(acquired)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    record_attestations(root, (request.authorization,))
    applied = lease_takeover.execute_lease_takeover(root=root, request=request)
    assert applied["verdict"] == "pass"

    monkeypatch.setattr(lease_takeover, "minted_binding", lambda: None)
    replay = lease_takeover.execute_lease_takeover(root=root, request=request)

    assert replay["verdict"] == "pass"
    assert replay["state"] == "taken_over"


def test_a_takeover_inside_the_transaction_refuses_an_unbound_replacement(lease_context):
    """A binding recorded before the write lock is read again inside it, never dropped unseen."""
    _root, database, acquired = lease_context
    request = _takeover(acquired)

    with pytest.raises(ValueError, match="lease_binding_unavailable:work/example"):
        lease_storage.takeover_lease(database, request=request, binding=None)

    assert lease_projection.observe_lease(database, "work/example").record() == acquired


@pytest.mark.parametrize("recovery_actor", [SOURCE, ""])
def test_public_lease_takeover_requires_accepted_authorization_and_is_idempotent(
    lease_context, monkeypatch: pytest.MonkeyPatch, recovery_actor: str
) -> None:
    root, database, acquired = lease_context
    request = _takeover(acquired)
    monkeypatch.setenv("ETHOS_ACTOR", TARGET)
    record_attestations(root, (request.authorization,))
    applied = lease_takeover.execute_lease_takeover(root=root, request=request)
    recovered = lease_takeover.execute_lease_takeover(root=root, request=request)
    lease, recovered_lease = applied["lease"], recovered["lease"]
    assert isinstance(lease, dict)
    assert isinstance(recovered_lease, dict)

    assert (applied["verdict"], applied["state"], lease["holder_ref"]) == (
        "pass",
        "taken_over",
        TARGET,
    )
    assert (recovered["verdict"], recovered["state"], recovered_lease["generation"]) == (
        "pass",
        "taken_over",
        2,
    )
    monkeypatch.setenv("ETHOS_ACTOR", recovery_actor)
    denied = lease_takeover.execute_lease_takeover(root=root, request=request)
    assert denied["verdict"] == "block", "recovery readmission bypassed the current actor"
    assert denied["required_gaps"] == ["lease_holder_mismatch:work/example"]
    _selected, records = read_attestation_set(root)
    assert len([item for item in records if item.payload.kind == "effect:native"]) == 2
    revoked = revoke_lease(database, request=_operation(lease, "revoke"))
    assert revoked == {
        "revoked": True,
        "lane_ref": "work/example",
        "holder_ref": TARGET,
        "generation": 2,
        "expires_at": lease["expires_at"],
    }
    assert lease_projection.observe_lease(database, "work/example").state == "missing"


@pytest.mark.parametrize(
    ("accepted_count", "actor", "request_updates", "gap"),
    [
        (0, TARGET, {}, "lease_takeover_authorization_unaccepted"),
        (1, SOURCE, {}, "lease_holder_mismatch:work/example"),
        (1, TARGET, {"generation": 2}, "lease_takeover_generation_drift"),
        (1, TARGET, {"source_holder_ref": TARGET}, "lease_takeover_generation_drift"),
    ],
)
def test_public_lease_takeover_rejects_unaccepted_or_drifted_coordinates(
    lease_context, monkeypatch, accepted_count, actor, request_updates, gap
) -> None:
    root, database, acquired = lease_context
    request = _takeover(acquired).model_copy(update=request_updates)
    monkeypatch.setenv("ETHOS_ACTOR", actor)
    if accepted_count:
        record_attestations(root, (request.authorization,))

    report = lease_takeover.execute_lease_takeover(root=root, request=request)

    assert report["verdict"] == "block"
    gaps = report["required_gaps"]
    assert isinstance(gaps, list)
    assert gap in gaps
    assert lease_projection.observe_lease(database, "work/example").record() == acquired
