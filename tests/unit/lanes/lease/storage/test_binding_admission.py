"""The holder binding: admission to a generation, recording it, and reading it back."""

import sqlite3
from contextlib import closing

import pytest

import ethos.adapters.holder_identity as holder_identity
import ethos.adapters.mutation.lane_lifecycle.lease.operation as lease_operation
import ethos.adapters.store.state.lease.lifecycle.transitions as lease_storage
import ethos.adapters.store.state.lease.projection as lease_projection
from ethos.adapters.store.state.lease.lifecycle.effects import migrate_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import record_binding
from tests.support.lifecycle_cases import BINDING
from tests.support.lifecycle_cases import CASE_TARGET
from tests.support.lifecycle_cases import observe_session
from tests.support.lifecycle_cases import operation_request
from tests.support.lifecycle_cases import strict_lease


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
    report = lease_operation.execute_lease_operation(root=root, request=operation_request(acquired))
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
    renewed = lease_operation.execute_lease_operation(
        root=root, request=operation_request(acquired)
    )
    assert renewed["required_gaps"] == []
    assert renewed["lease"]["generation"] == 2
    assert renewed["lease"]["holder_binding"] == BINDING.model_dump(mode="json")


def test_a_bound_generation_is_not_recognized_by_a_run_without_a_lineage() -> None:
    """A declared run reacquiring a bound generation is a takeover, not a recognition.

    Its own run mints no binding, so nothing it presents proves it is the bound session, and the
    label it declares is the one `self_identity_gaps` compares already. Two unbound Leases decide
    on the four coordinates alone; two bindings name one session or they do not.
    """
    bound = strict_lease(holder="agent:claude:session:local_test", holder_binding=BINDING)
    declared = strict_lease(holder="agent:claude:session:local_test", holder_binding=None)
    assert lease_storage.same_session(bound, declared) is False
    assert lease_storage.same_session(declared, bound) is False
    other = strict_lease(holder="agent:claude:session:local_other", holder_binding=None)
    assert lease_storage.same_session(bound, other) is False
    unbound = strict_lease(holder="agent:test:case:target", holder_binding=None)
    assert lease_storage.same_session(unbound, unbound) is True
    assert lease_storage.same_session(bound, bound) is True


def test_record_binding_refuses_a_mint_the_store_does_not_hold(lease_context) -> None:
    """A binding names a generation the store holds; a mint it does not hold is no absence."""
    _root, database, _acquired = lease_context
    with closing(sqlite3.connect(database)) as connection, connection:
        lease = lease_projection.observe_lease_from_connection(connection, "work/example").lease
        assert lease is not None
        connection.execute("delete from leases where lane_ref = ?", ("work/example",))
        with pytest.raises(ValueError, match="lease_generation_stale:work/example"):
            record_binding(connection, lease, BINDING)


@pytest.mark.parametrize(
    ("rewrite", "value"),
    [
        ("update leases set holder_ref = ? where lane_ref = ?", CASE_TARGET),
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


def test_an_unreadable_holder_binding_is_refused_as_an_unread_row(lease_context) -> None:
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
    with pytest.raises(ValueError, match="lease_binding_unreadable:work/example"):
        lease_storage.acquire_or_recognize_lease(
            database,
            lease=observed.lease.model_copy(update={"holder_binding": BINDING}),
            recheck=lambda: None,
        )
    # A write by the session the binding named finds the row unread, and nothing is written.
    report = lease_operation.execute_lease_operation(root=root, request=operation_request(acquired))
    assert report["required_gaps"] == ["lease_binding_unreadable:work/example"]
    assert lease_projection.observe_lease(database, "work/example").record() == observed.record()


def test_a_transfer_refuses_to_replace_an_unreadable_binding_with_none(lease_context) -> None:
    """A transfer's generation binds nothing, so writing it would drop the row unread."""
    _root, database, acquired = lease_context
    with closing(sqlite3.connect(database)) as connection:
        connection.execute(
            "update lease_bindings set binding_json = ? where lane_ref = ?",
            ('{"runtime": ""}', acquired["lane_ref"]),
        )
        connection.commit()
    before = lease_projection.observe_lease(database, "work/example").record()

    # The storage layer is reached here without the operation's preflight, as a direct caller
    # would, and with the binding the transfer path itself uses: a transfer ignores the caller's
    # binding, so passing one would mask whether the row survives its own `None`.
    with pytest.raises(ValueError, match="lease_binding_unreadable:work/example"):
        lease_storage.apply_lease_operation(
            database,
            request=operation_request(acquired, "transfer", target_holder_ref=CASE_TARGET),
            binding=None,
        )
    assert lease_projection.observe_lease(database, "work/example").record() == before


def test_a_rename_refuses_to_move_an_unreadable_binding(lease_context) -> None:
    """Moving the row would leave the renamed lane plainly unbound and lose the refusal it earns."""
    _root, database, acquired = lease_context
    with closing(sqlite3.connect(database)) as connection:
        connection.execute(
            "update lease_bindings set binding_json = ? where lane_ref = ?",
            ('{"runtime": ""}', acquired["lane_ref"]),
        )
        connection.commit()
    before = lease_projection.observe_lease(database, "work/example").record()

    with pytest.raises(ValueError, match=r"^lease_binding_unreadable:work/example$"):
        migrate_lease(
            database,
            request=operation_request(acquired, "rename"),
            target="work/renamed",
            recheck=lambda: None,
        )
    assert lease_projection.observe_lease(database, "work/example").record() == before
    assert lease_projection.observe_lease(database, "work/renamed").state == "missing"
