"""An authorized holder records its binding on one unbound Lease generation of its own lane."""

import sqlite3
from contextlib import closing
from typing import Any

import pytest

import ethos.adapters.mutation.lane_lifecycle.lease.rebind as lease_rebind
import ethos.adapters.store.state.lease.lifecycle.effects as lease_effects
import ethos.adapters.store.state.lease.lifecycle.transitions as lease_storage
import ethos.adapters.store.state.lease.projection as lease_projection
from ethos.adapters.store.state.lease.lifecycle.effects import rebind_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.coordination import LeaseOperationRequest
from tests.support.governed_repository import init_repo_with_candidate
from tests.support.lifecycle_cases import BINDING
from tests.support.lifecycle_cases import observe_session
from tests.support.lifecycle_cases import refuse_store_write
from tests.support.lifecycle_cases import strict_lease

# The holder names the session its binding carries, as a session's own ref does.
HOLDER = "agent:claude:session:local_test"
OTHER = "agent:claude:session:local_other"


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


def test_rebind_names_a_missing_lease(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    repo, lease = _lease(tmp_path)
    _patch_identity(monkeypatch)
    missing = lease.model_copy(update={"lane_ref": "work/absent"})
    absent = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(missing, apply=False), authorize=False
    )
    assert absent["required_gaps"] == ["work_lane_missing_lease:work/absent"]


@pytest.mark.parametrize(
    ("recorded", "apply", "binding", "error"),
    [
        (None, False, BINDING, "lease_apply_required:rebind"),
        (None, True, None, "lease_binding_unavailable"),
        ("local_other", True, BINDING, "lease_rebind_raced:work/example"),
        ("local_test", True, BINDING, ""),
    ],
)
def test_the_store_keeps_the_first_binding_and_records_only_an_applied_one(
    tmp_path, recorded, apply, binding, error
) -> None:
    """The store's own guards, behind the adapter's, leave the generation's binding as it was.

    A binding that another rebind recorded between this one's read and its write stands: the same
    session's is the no-op this rebind asked for, and another session's is a race it lost.
    """
    repo, lease = _lease(tmp_path)
    # The recorded row differs from this rebind's binding beyond the session, so keeping it is
    # recognisable even where the two name the same session.
    before = (
        BINDING.model_copy(update={"session_id": recorded, "control_pid": 424242})
        if recorded
        else None
    )
    if before is not None:
        with closing(sqlite3.connect(state_database(repo))) as connection:
            lease_storage.record_binding(connection, lease, before)
            connection.commit()
    request = _request(lease, apply=apply)
    if error:
        with pytest.raises(ValueError, match=error):
            rebind_lease(state_database(repo), request=request, binding=binding)
    else:
        rebind_lease(state_database(repo), request=request, binding=binding)
    observed = lease_projection.observe_lease(state_database(repo), "work/example").lease
    assert observed is not None
    assert observed.holder_binding == before


@pytest.mark.parametrize(
    ("holder", "actor", "binding", "authorize", "gap"),
    [
        (HOLDER, OTHER, BINDING, True, "lease_holder_mismatch:work/example"),
        (HOLDER, HOLDER, BINDING, False, "authorization_required"),
        (HOLDER, HOLDER, None, True, "lease_binding_unavailable:work/example"),
        *(
            (ref, ref, BINDING, True, "lease_rebind_ref_not_own_session:work/example")
            for ref in ("agent:claude:session:test", "agent:test:case:h", "codex:desktop:session:x")
        ),
    ],
)
def test_rebind_refuses_and_writes_nothing(
    tmp_path, monkeypatch: pytest.MonkeyPatch, holder, actor, binding, authorize, gap
) -> None:
    """Each refusal leaves the Lease as it was.

    The cases: a caller that is not the holder, an apply without authorization, an identity that
    cannot be read, and a ref that names another session or none, which takeover moves instead.
    """
    repo, lease = _lease(tmp_path, holder_ref=holder)
    before = _observe(repo)
    monkeypatch.setenv("ETHOS_ACTOR", actor)
    monkeypatch.setattr(lease_rebind, "minted_binding", lambda: binding)
    refused = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(lease, apply=True), authorize=authorize
    )
    assert (refused["verdict"], refused["required_gaps"]) == ("block", [gap])
    assert _observe(repo) == before


@pytest.mark.parametrize("raised", [OSError("no lineage"), ValueError("bad binding")])
def test_a_caller_whose_identity_cannot_be_read_is_refused_not_raised(
    tmp_path, monkeypatch: pytest.MonkeyPatch, raised: Exception
) -> None:
    """A mint that cannot read its lineage names its registered gap beside the missing binding."""
    repo, lease = _lease(tmp_path)
    before = _observe(repo)
    monkeypatch.setenv("ETHOS_ACTOR", HOLDER)

    def unreadable():
        raise raised

    monkeypatch.setattr(lease_rebind, "minted_binding", unreadable)
    refused = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(lease, apply=True), authorize=True
    )
    assert (refused["verdict"], refused["required_gaps"]) == (
        "block",
        ["lease_binding_unavailable:work/example", "lease_identity_unavailable:work/example"],
    )
    assert _observe(repo) == before


def test_a_store_that_cannot_take_the_binding_is_refused_with_its_bounded_cause(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A rebind whose write the store refuses names the store code, never the store's message."""
    repo, lease = _lease(tmp_path)
    before = _observe(repo)
    _patch_identity(monkeypatch)

    monkeypatch.setattr(lease_rebind, "rebind_lease", refuse_store_write)
    refused = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(lease, apply=True), authorize=True
    )
    assert (refused["verdict"], refused["required_gaps"]) == (
        "block",
        ["lease_store_unavailable:work/example"],
    )
    assert refused["diagnostics"] == [{"kind": "store_unavailable", "message": "OperationalError"}]
    assert _observe(repo) == before


def test_a_rebind_that_cannot_confirm_its_commit_is_unknown(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The binding write goes through the uncertain boundary, never a bare commit."""
    repo, lease = _lease(tmp_path)
    _patch_identity(monkeypatch)

    def unconfirmed(_connection, lane_ref: str) -> None:
        raise CommitUncertainError(lane_ref, sqlite3.OperationalError("disk I/O error"))

    monkeypatch.setattr(lease_effects, "commit_or_uncertain", unconfirmed)
    message = "lease_commit_uncertain:work/example"
    with pytest.raises(CommitUncertainError, match=message):
        rebind_lease(state_database(repo), request=_request(lease, apply=True), binding=BINDING)


def test_a_rebind_the_store_cannot_confirm_reads_unknown(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unconfirmable commit is unknown, not a refusal the store made."""
    repo, lease = _lease(tmp_path)
    _patch_identity(monkeypatch)

    def unconfirmed(_database, **_kwargs):
        branch = "work/example"
        raise CommitUncertainError(branch, sqlite3.OperationalError("disk I/O error"))

    monkeypatch.setattr(lease_rebind, "rebind_lease", unconfirmed)
    refused = lease_rebind.execute_lease_rebind(
        root=repo, request=_request(lease, apply=True), authorize=True
    )
    assert (refused["verdict"], refused["required_gaps"]) == (
        "unknown",
        ["lease_commit_uncertain:work/example"],
    )
