"""Takeover: the authorization it needs, the coordinates it must match, and its recovery."""

import pytest

import ethos.adapters.mutation.lane_lifecycle.lease.takeover as lease_takeover
import ethos.adapters.store.state.lease.projection as lease_projection
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from tests.support.governed_repository import SOURCE_HOLDER
from tests.support.lifecycle_cases import CASE_TARGET
from tests.support.lifecycle_cases import assert_commit_uncertain_report
from tests.support.lifecycle_cases import break_commit
from tests.support.lifecycle_cases import case_takeover
from tests.support.lifecycle_cases import observe_session
from tests.support.lifecycle_cases import operation_request
from tests.support.lifecycle_cases import takeover_request

SOURCE = SOURCE_HOLDER


def test_a_takeover_refuses_a_ref_that_contradicts_the_observed_session(
    lease_context, monkeypatch
) -> None:
    root, database, acquired = lease_context
    other = "agent:claude:session:local_other"
    observe_session(monkeypatch, "local_real")
    monkeypatch.setenv("ETHOS_ACTOR", other)
    request = takeover_request(acquired, target=other)
    record_attestations(root, (request.authorization,))
    report = lease_takeover.execute_lease_takeover(root=root, request=request)
    assert (report["verdict"], report["required_gaps"]) == (
        "block",
        [f"lease_holder_ref_contradicts_derived_identity:{other}"],
    )
    assert lease_projection.observe_lease(database, "work/example").record() == acquired


@pytest.mark.parametrize("recovery_actor", [SOURCE, ""])
def test_public_lease_takeover_requires_accepted_authorization_and_is_idempotent(
    lease_context, monkeypatch: pytest.MonkeyPatch, recovery_actor: str
) -> None:
    root, database, acquired = lease_context
    request = case_takeover(acquired)
    monkeypatch.setenv("ETHOS_ACTOR", CASE_TARGET)
    record_attestations(root, (request.authorization,))
    applied = lease_takeover.execute_lease_takeover(root=root, request=request)
    recovered = lease_takeover.execute_lease_takeover(root=root, request=request)
    lease, recovered_lease = applied["lease"], recovered["lease"]
    assert isinstance(lease, dict)
    assert isinstance(recovered_lease, dict)

    assert (applied["verdict"], applied["state"], lease["holder_ref"]) == (
        "pass",
        "taken_over",
        CASE_TARGET,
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
    revoked = revoke_lease(database, request=operation_request(lease, "revoke"))
    assert revoked == {
        "revoked": True,
        "lane_ref": "work/example",
        "holder_ref": CASE_TARGET,
        "generation": 2,
        "expires_at": lease["expires_at"],
    }
    assert lease_projection.observe_lease(database, "work/example").state == "missing"


@pytest.mark.parametrize(
    ("accepted_count", "actor", "request_updates", "expected"),
    [
        (0, CASE_TARGET, {}, ["lease_takeover_authorization_unaccepted"]),
        (1, SOURCE, {}, ["lease_holder_mismatch:work/example"]),
        (
            1,
            CASE_TARGET,
            {"generation": 2},
            ["lease_takeover_generation_drift", "lease_takeover_authorization_drift"],
        ),
        (
            1,
            CASE_TARGET,
            {"source_holder_ref": CASE_TARGET},
            ["lease_takeover_generation_drift", "lease_takeover_authorization_drift"],
        ),
    ],
)
def test_public_lease_takeover_rejects_unaccepted_or_drifted_coordinates(
    lease_context, monkeypatch, accepted_count, actor, request_updates, expected
) -> None:
    root, database, acquired = lease_context
    request = case_takeover(acquired).model_copy(update=request_updates)
    monkeypatch.setenv("ETHOS_ACTOR", actor)
    if accepted_count:
        record_attestations(root, (request.authorization,))

    report = lease_takeover.execute_lease_takeover(root=root, request=request)

    assert report["verdict"] == "block"
    assert report["required_gaps"] == expected
    assert lease_projection.observe_lease(database, "work/example").record() == acquired


def test_a_takeover_whose_commit_fails_reads_unknown(lease_context, monkeypatch) -> None:
    """A commit nobody can confirm is reported unknown, as reacquire reports the same error."""
    root, _database, acquired = lease_context
    request = case_takeover(acquired)
    monkeypatch.setenv("ETHOS_ACTOR", CASE_TARGET)
    record_attestations(root, (request.authorization,))
    break_commit(monkeypatch)
    report = lease_takeover.execute_lease_takeover(root=root, request=request)
    assert_commit_uncertain_report(report)
