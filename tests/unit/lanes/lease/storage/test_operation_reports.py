"""What the operation and takeover boundaries report: gaps, verdicts and diagnostics."""

import sqlite3

import pytest

import ethos.adapters.mutation.lane_lifecycle.lease.operation as lease_operation
import ethos.adapters.mutation.lane_lifecycle.lease.takeover as lease_takeover
import ethos.adapters.store.state.lease.projection as lease_projection
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.contracts.coordination import LeaseTakeoverRequest
from tests.support.governed_repository import SOURCE_HOLDER
from tests.support.lifecycle_cases import BINDING
from tests.support.lifecycle_cases import CASE_TARGET
from tests.support.lifecycle_cases import assert_commit_uncertain_report
from tests.support.lifecycle_cases import break_commit
from tests.support.lifecycle_cases import case_takeover
from tests.support.lifecycle_cases import observe_session
from tests.support.lifecycle_cases import operation_request

SOURCE = SOURCE_HOLDER

_LOCKED = sqlite3.OperationalError("locked")
_STALE = ValueError("lease_generation_stale:work/example")
_DIAGNOSTIC = [{"kind": "store_unavailable", "message": "OperationalError"}]


@pytest.mark.parametrize(
    ("takeover", "error", "gaps", "diagnostics"),
    [
        (False, _LOCKED, ["lease_store_unavailable:work/example"], _DIAGNOSTIC),
        (True, _LOCKED, ["lease_store_unavailable:work/example"], _DIAGNOSTIC),
        (False, _STALE, ["lease_generation_stale:work/example"], None),
        (True, _STALE, ["lease_generation_stale:work/example"], None),
    ],
    ids=["renew-sqlite", "takeover-sqlite", "renew-refusal", "takeover-refusal"],
)
def test_public_lease_storage_failure_preserves_generation(
    lease_context, monkeypatch, takeover, error, gaps, diagnostics
):
    root, database, acquired = lease_context
    request = case_takeover(acquired) if takeover else operation_request(acquired)
    module = lease_takeover if takeover else lease_operation
    if isinstance(request, LeaseTakeoverRequest):
        monkeypatch.setenv("ETHOS_ACTOR", CASE_TARGET)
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
    assert (report["verdict"], report["state"], report["required_gaps"], report["lease"]) == (
        "block",
        "blocked",
        gaps,
        {},
    )
    # A refused write names its sqlite condition, never the store's own message; a refusal
    # without one carries no diagnostics at all.
    assert ("diagnostics" in report, report.get("diagnostics")) == (
        diagnostics is not None,
        diagnostics,
    )
    assert lease_projection.observe_lease(database, "work/example").record() == acquired
    assert read_attestation_set(root) == before


def test_public_lease_operation_refuses_a_caller_whose_identity_cannot_be_read(
    lease_context, monkeypatch
):
    root, database, acquired = lease_context

    def unreadable():
        message = "the process table cannot be read"
        raise OSError(message)

    monkeypatch.setattr(lease_operation, "minted_binding", unreadable)
    report = lease_operation.execute_lease_operation(root=root, request=operation_request(acquired))
    assert (report["verdict"], report["state"], report["required_gaps"], report["lease"]) == (
        "block",
        "blocked",
        ["lease_identity_unavailable:work/example"],
        {},
    )
    assert report["diagnostics"] == [{"kind": "identity_unreadable", "message": "OSError"}]
    assert lease_projection.observe_lease(database, "work/example").record() == acquired


@pytest.mark.parametrize("operation", ["renew", "transfer"])
def test_public_lease_operation_projects_and_applies_exact_four_coordinate_cas(
    lease_context, operation
):
    root, _database, acquired = lease_context
    request = operation_request(
        acquired, operation, target_holder_ref=CASE_TARGET if operation == "transfer" else ""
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
    assert lease["holder_ref"] == (CASE_TARGET if operation == "transfer" else SOURCE)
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


def test_the_lease_decision_reports_the_identity_basis(lease_context, monkeypatch) -> None:
    root, _database, acquired = lease_context
    request = operation_request(acquired).model_copy(update={"apply": False})
    # Below a Claude ancestor the caller's identity is derived; below none it is only declared.
    for session, basis in ((BINDING.session_id, "derived"), (None, "declared")):
        observe_session(monkeypatch, session)
        decided = lease_operation.execute_lease_operation(root=root, request=request)
        decision = decided["mutation"]["decision"]
        assert decision["decision_basis"]["identity_basis"] == basis
        # A declared basis keeps the decision at the lease row's own boundary: no identity
        # enforcement is claimed on top of the state comparison.
        assert decision["decision_basis"]["enforcement_boundary"] == (
            "local_sqlite_compare_and_swap"
        )


@pytest.mark.parametrize(
    ("operation", "changes", "expected"),
    [
        ("unknown", {}, ["lease_operation_unknown:unknown"]),
        ("renew", {"status": {"role": "accepted_root"}}, ["work_lane_required"]),
        ("renew", {"status": {"branch": "work/other"}}, ["lane_branch_mismatch"]),
        ("renew", {"lease": "missing"}, ["work_lane_missing_lease:work/example"]),
        ("renew", {"lease": "unknown"}, ["work_lane_lease_unknown:work/example"]),
        ("resume", {}, ["lease_not_expired:work/example"]),
        ("renew", {"request": {"generation": 2}}, ["lease_generation_stale:work/example"]),
        ("renew", {"actor": CASE_TARGET}, ["lease_holder_mismatch:work/example"]),
        ("transfer", {}, ["target_holder_ref_required"]),
        (
            "resume",
            {"request": {"contrary_decision": True}},
            ["lease_not_expired:work/example", "lease_resume_blocked_by_decision"],
        ),
    ],
)
def test_public_lease_operation_fails_closed_with_one_precise_reason(
    lease_context, monkeypatch, operation, changes, expected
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
    request = operation_request(acquired, operation).model_copy(update=changes.get("request", {}))
    report = lease_operation.execute_lease_operation(root=root, request=request)
    assert report["verdict"] == ("unknown" if changes.get("lease") == "unknown" else "block")
    gaps = report["required_gaps"]
    # One precise reason: a report that also carried a stale generation, a dirty lane or a
    # second identity gap would leave the caller guessing which one the operation failed on.
    assert gaps == expected
    assert report["lease"] == {}


def test_a_commit_that_fails_reads_unknown_not_blocked(lease_context, monkeypatch) -> None:
    """A commit nobody can confirm reduces to an outcome unknown, never a refusal the store made."""
    root, _database, acquired = lease_context
    break_commit(monkeypatch)
    report = lease_operation.execute_lease_operation(root=root, request=operation_request(acquired))
    assert_commit_uncertain_report(report)
