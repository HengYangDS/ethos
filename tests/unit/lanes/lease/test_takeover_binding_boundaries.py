"""Takeover boundaries that depend on the generation's recorded binding."""

import sqlite3
from contextlib import closing

import pytest

import ethos.adapters.mutation.lane_lifecycle.lease.takeover as lease_takeover
import ethos.adapters.store.state.lease.lifecycle.transitions as lease_storage
import ethos.adapters.store.state.lease.projection as lease_projection
from ethos.adapters.repo.attestation_set import record_attestations
from tests.support.governed_repository import SOURCE_HOLDER
from tests.support.lifecycle_cases import CASE_TARGET
from tests.support.lifecycle_cases import case_takeover

SOURCE = SOURCE_HOLDER


def test_a_takeover_refuses_to_replace_a_binding_it_cannot_read(lease_context, monkeypatch):
    """A binding that cannot be read still binds: a caller that cannot bind may not replace it.

    The stored binding cannot be parsed at all, so nothing but the unreadable-binding rule is in
    play: the caller cannot mint a replacement, and that alone refuses it. The preview reaches
    the same verdict as the apply, so the rule is proved before any write.
    """
    root, database, acquired = lease_context
    request = case_takeover(acquired)
    monkeypatch.setenv("ETHOS_ACTOR", CASE_TARGET)
    record_attestations(root, (request.authorization,))
    with closing(sqlite3.connect(database)) as connection:
        connection.execute(
            "update lease_bindings set binding_json = ? where lane_ref = ?",
            ("not-a-binding", "work/example"),
        )
        connection.commit()
    monkeypatch.setattr(lease_takeover, "minted_binding", lambda: None)

    reached = []
    for apply in (False, True):
        report = lease_takeover.execute_lease_takeover(
            root=root, request=request.model_copy(update={"apply": apply})
        )
        reached.append((report["verdict"], report["required_gaps"]))

    assert reached == [
        ("block", ["lease_binding_unavailable:work/example"]),
        ("block", ["lease_binding_unavailable:work/example"]),
    ]
    observed = lease_projection.observe_lease(database, "work/example")
    assert observed.row is not None
    assert observed.row.holder_ref == SOURCE
    assert observed.binding_unreadable is True


def test_a_preview_and_an_apply_reach_one_binding_verdict(lease_context, monkeypatch):
    """A dry run of a takeover the caller cannot bind is refused before --apply, not after."""
    root, _database, acquired = lease_context
    planned = case_takeover(acquired).model_copy(update={"apply": False})
    monkeypatch.setenv("ETHOS_ACTOR", CASE_TARGET)
    record_attestations(root, (planned.authorization,))
    monkeypatch.setattr(lease_takeover, "minted_binding", lambda: None)

    reached = []
    for apply in (False, True):
        request = planned.model_copy(update={"apply": apply})
        report = lease_takeover.execute_lease_takeover(root=root, request=request)
        reached.append((report["verdict"], report["required_gaps"], report["lease"]))

    assert reached == [
        ("block", ["lease_binding_unavailable:work/example"], {}),
        ("block", ["lease_binding_unavailable:work/example"], {}),
    ]


def test_a_caller_that_cannot_mint_keeps_the_gaps_it_already_computed(lease_context, monkeypatch):
    """An identity that cannot be read is named beside the Lease state that already refused."""
    root, database, acquired = lease_context
    request = case_takeover(acquired)
    monkeypatch.setenv("ETHOS_ACTOR", CASE_TARGET)
    record_attestations(root, (request.authorization,))
    with closing(sqlite3.connect(database)) as connection:
        connection.execute(
            "update leases set expires_at = ? where lane_ref = ?",
            ("not-a-timestamp", "work/example"),
        )
        connection.commit()

    def unreadable():
        message = "the caller's lineage could not be read"
        raise OSError(message)

    monkeypatch.setattr(lease_takeover, "minted_binding", unreadable)

    report = lease_takeover.execute_lease_takeover(root=root, request=request)

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [
        "work_lane_lease_unknown:work/example",
        "lease_takeover_generation_drift",
        "lease_identity_unavailable:work/example",
    ]


def test_a_takeover_names_an_unknown_lease_before_its_generation_drift(lease_context, monkeypatch):
    """The shared Lease vocabulary names the unknown state, and a definite drift still blocks."""
    root, database, acquired = lease_context
    request = case_takeover(acquired)
    monkeypatch.setenv("ETHOS_ACTOR", CASE_TARGET)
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
    root, _database, acquired = lease_context
    request = case_takeover(acquired)
    monkeypatch.setenv("ETHOS_ACTOR", CASE_TARGET)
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
    request = case_takeover(acquired)

    with pytest.raises(ValueError, match="lease_binding_unavailable:work/example"):
        lease_storage.takeover_lease(database, request=request, binding=None)

    assert lease_projection.observe_lease(database, "work/example").record() == acquired


def test_a_replay_is_not_recognised_once_the_lease_no_longer_reads(lease_context, monkeypatch):
    """Coordinates that match an applied takeover do not make an unread Lease a taken-over one."""
    root, database, acquired = lease_context
    request = case_takeover(acquired)
    monkeypatch.setenv("ETHOS_ACTOR", CASE_TARGET)
    record_attestations(root, (request.authorization,))
    assert lease_takeover.execute_lease_takeover(root=root, request=request)["verdict"] == "pass"
    with closing(sqlite3.connect(database)) as connection:
        connection.execute(
            "update leases set expires_at = ? where lane_ref = ?",
            ("not-a-timestamp", "work/example"),
        )
        connection.commit()

    replay = lease_takeover.execute_lease_takeover(root=root, request=request)

    assert (replay["verdict"], replay["required_gaps"]) == (
        "block",
        ["work_lane_lease_unknown:work/example", "lease_takeover_generation_drift"],
    )
