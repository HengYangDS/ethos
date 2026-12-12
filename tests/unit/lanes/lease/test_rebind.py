"""An authorized holder records its binding on one unbound Lease generation of its own lane."""

import sqlite3
from contextlib import closing
from datetime import UTC
from datetime import datetime
from typing import Any

import pytest

import ethos.adapters.mutation.lane_lifecycle.lease.rebind as lease_rebind
import ethos.adapters.store.state.lease.lifecycle.transitions as lease_storage
import ethos.adapters.store.state.lease.projection as lease_projection
from ethos.adapters.store.state.lease.lifecycle.effects import rebind_lease
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.coordination import HolderBinding
from ethos.contracts.coordination import LeaseOperationRequest
from tests.support.governed_repository import init_repo_with_candidate
from tests.support.lifecycle_cases import observe_session
from tests.support.lifecycle_cases import strict_lease

# The holder names the session its binding carries, as a session's own ref does.
HOLDER = "agent:claude:session:local_test"
OTHER = "agent:claude:session:local_other"
BINDING = HolderBinding(
    runtime="claude",
    session_id="local_test",
    control_pid=4242,
    control_started_at="Thu Dec 11 20:55:00 2026",
    recorded_at=datetime.now(UTC),
)


def _lease(tmp_path, **updates: Any):
    repo, _candidate = init_repo_with_candidate(tmp_path)
    # A generation minted before holder identity was recorded carries no binding.
    lease = strict_lease(holder=HOLDER, **{"holder_binding": None, **updates})
    lease_storage.acquire_lease(state_database(repo), lease=lease)
    return repo, lease


def _request(lease, *, apply: bool) -> LeaseOperationRequest:
    return LeaseOperationRequest(
        operation="rebind",
        branch=lease.lane_ref,
        holder_ref=lease.holder_ref.serialize(),
        generation=lease.generation,
        expires_at=lease.expires_at.isoformat(),
        apply=apply,
    )


def _observe(repo) -> dict[str, object]:
    return lease_projection.observe_lease(state_database(repo), "work/example").record()


def _patch_identity(monkeypatch: pytest.MonkeyPatch, *, holder: str = HOLDER) -> None:
    monkeypatch.setenv("ETHOS_ACTOR", holder)
    monkeypatch.setattr(lease_rebind, "minted_binding", lambda: BINDING)


def test_a_rebind_preview_names_the_authorized_apply_it_would_perform(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo, lease = _lease(tmp_path)
    _patch_identity(monkeypatch)
    preview = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(lease, apply=False), authorize=False
    )
    assert preview["verdict"] == "pass"
    assert preview["state"] == "planned"
    assert preview["required_gaps"] == []
    assert preview["lease"] == _observe(repo)


def test_rebind_records_the_minted_binding_without_moving_the_generation(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo, lease = _lease(tmp_path)
    _patch_identity(monkeypatch)
    applied = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(lease, apply=True), authorize=True
    )
    observed = lease_projection.observe_lease(state_database(repo), "work/example")
    assert applied["verdict"] == "pass"
    assert observed.lease is not None
    assert observed.lease.holder_binding == BINDING
    assert (
        observed.lease.generation,
        observed.lease.expires_at,
        observed.lease.holder_ref.serialize(),
    ) == (lease.generation, lease.expires_at, lease.holder_ref.serialize())


def test_rebind_refuses_a_caller_that_is_not_the_lease_holder(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo, lease = _lease(tmp_path)
    before = _observe(repo)
    _patch_identity(monkeypatch, holder=OTHER)
    refused = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(lease, apply=True), authorize=True
    )
    assert refused["verdict"] == "block"
    assert refused["required_gaps"] == ["lease_holder_mismatch:work/example"]
    assert _observe(repo) == before


def test_rebind_requires_an_explicit_authorization_to_apply(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo, lease = _lease(tmp_path)
    before = _observe(repo)
    _patch_identity(monkeypatch)
    refused = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(lease, apply=True), authorize=False
    )
    assert refused["verdict"] == "block"
    assert "authorization_required" in refused["required_gaps"]
    assert _observe(repo) == before


@pytest.mark.parametrize(
    ("session", "verdict", "state"),
    [("local_test", "pass", "already_bound"), ("local_other", "block", "blocked")],
)
def test_rebind_leaves_an_already_bound_generation_unchanged(
    tmp_path, monkeypatch: pytest.MonkeyPatch, session: str, verdict: str, state: str
) -> None:
    repo, lease = _lease(tmp_path, holder_binding=BINDING)
    _patch_identity(monkeypatch)
    observe_session(monkeypatch, session)
    applied = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(lease, apply=True), authorize=True
    )
    # The no-op belongs to the session the binding names; any other caller is refused.
    assert (applied["verdict"], applied["state"]) == (verdict, state)
    observed = lease_projection.observe_lease(state_database(repo), "work/example")
    assert observed.lease is not None
    assert observed.lease.holder_binding == BINDING


@pytest.mark.parametrize(
    "holder", ["agent:claude:session:test", "agent:test:case:holder", "codex:desktop:session:x"]
)
def test_rebind_refuses_a_ref_that_names_no_session_of_its_own(
    tmp_path, monkeypatch: pytest.MonkeyPatch, holder: str
) -> None:
    """A ref that names another session, or none, is moved by takeover, not rebound."""
    repo, lease = _lease(tmp_path, holder_ref=holder)
    before = _observe(repo)
    _patch_identity(monkeypatch, holder=holder)
    refused = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(lease, apply=True), authorize=True
    )
    assert refused["required_gaps"] == ["lease_rebind_ref_not_own_session:work/example"]
    assert _observe(repo) == before


def test_rebind_names_a_missing_lease_and_a_lost_race(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo, lease = _lease(tmp_path)
    _patch_identity(monkeypatch)
    missing = lease.model_copy(update={"lane_ref": "work/absent"})
    absent = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(missing, apply=False), authorize=False
    )
    assert absent["required_gaps"] == ["work_lane_missing_lease:work/absent"]
    # Another session bound the generation between this rebind's read and its write.
    other = BINDING.model_copy(update={"session_id": "local_other"})
    request = _request(lease, apply=True)
    with closing(sqlite3.connect(state_database(repo))) as connection:
        lease_storage.record_binding(connection, lease, other)
        connection.commit()
    with pytest.raises(ValueError, match="lease_rebind_raced:work/example"):
        rebind_lease(state_database(repo), request=request, binding=BINDING)


def test_rebind_names_an_unavailable_derived_identity(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo, lease = _lease(tmp_path)
    before = _observe(repo)
    monkeypatch.setenv("ETHOS_ACTOR", HOLDER)
    monkeypatch.setattr(lease_rebind, "minted_binding", lambda: None)
    refused = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(lease, apply=True), authorize=True
    )
    assert refused["verdict"] == "block"
    assert "lease_binding_unavailable" in refused["required_gaps"]
    assert _observe(repo) == before
