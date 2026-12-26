"""The absorbed ref's Lease row: an expired row is revoked, any other state is refused."""

import sqlite3
from typing import TYPE_CHECKING

import ethos.adapters.mutation.lane_retirement.absorbed_lease as absorbed_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_lease
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.adapters.store.state.schema import state_database
from tests.support.governed_repository import exact_lease
from tests.support.governed_repository import git
from tests.unit.lanes.retirement.test_absorbed_ref_retirement import absorbed_ref
from tests.unit.lanes.retirement.test_absorbed_ref_retirement import retire_absorbed_ref

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

BRANCH = "work/absorbed"


def test_absorbed_ref_retires_an_expired_lease_row(tmp_path: Path) -> None:
    """An expired Lease row on the absorbed ref is revoked after the deletion."""
    repo, source, accepted = absorbed_ref(tmp_path)
    acquire_lease(
        state_database(repo),
        lease=exact_lease(
            branch="work/absorbed", holder_ref="agent:test:case:holder", ttl_seconds=-60
        ),
    )
    planned = retire_absorbed_ref(
        repo, branch="work/absorbed", source=source, accepted=accepted, apply=False
    )
    assert (planned["verdict"], planned["state"], planned["required_gaps"]) == (
        "pass",
        "ready_to_retire_absorbed_ref",
        [],
    )
    applied = retire_absorbed_ref(repo, branch="work/absorbed", source=source, accepted=accepted)
    assert (applied["verdict"], applied["state"], applied["required_gaps"]) == (
        "pass",
        "retired_absorbed_ref",
        [],
    )
    assert applied["data"]["retired"]["lease_state"] == "missing"
    assert observe_lease(state_database(repo), "work/absorbed").state == "missing"
    assert git(repo, "branch", "--list", "work/absorbed") == ""


def test_absorbed_ref_refuses_a_valid_lease_row(tmp_path: Path) -> None:
    repo, source, accepted = absorbed_ref(tmp_path)
    acquire_lease(
        state_database(repo),
        lease=exact_lease(branch="work/absorbed", holder_ref="agent:test:case:holder"),
    )
    held = retire_absorbed_ref(
        repo, branch="work/absorbed", source=source, accepted=accepted, apply=False
    )
    assert held["required_gaps"] == ["absorbed_ref_lease_valid"]
    assert git(repo, "rev-parse", "work/absorbed") == source


def test_absorbed_ref_blocks_when_the_expired_row_drifts_before_the_effect(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo, source, accepted = absorbed_ref(tmp_path)
    acquire_lease(
        state_database(repo),
        lease=exact_lease(
            branch="work/absorbed", holder_ref="agent:test:case:holder", ttl_seconds=-60
        ),
    )
    original = absorbed_lease.leases_by_branch
    calls = 0

    def renewed(root: Path) -> dict[str, dict[str, object]]:
        nonlocal calls
        calls += 1
        if calls == 1:
            return original(root)
        return {}

    monkeypatch.setattr(absorbed_lease, "leases_by_branch", renewed)
    payload = retire_absorbed_ref(
        repo,
        branch="work/absorbed",
        source=source,
        accepted=accepted,
        apply=True,
        blocked=True,
    )
    assert payload["verdict"] == "block"
    assert payload["required_gaps"] == ["absorbed_ref_lease_drift"]
    assert git(repo, "rev-parse", "work/absorbed") == source


def test_absorbed_ref_names_the_cause_when_the_expired_row_survives_the_deletion(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A revocation the store refuses leaves the row and the report says why."""
    repo, source, accepted = absorbed_ref(tmp_path)
    acquire_lease(
        state_database(repo),
        lease=exact_lease(
            branch="work/absorbed", holder_ref="agent:test:case:holder", ttl_seconds=-60
        ),
    )

    def stale(*_args, **_kwargs):
        message = "lease_generation_stale:work/absorbed"
        raise ValueError(message)

    monkeypatch.setattr(absorbed_lease, "revoke_lease", stale)
    payload = retire_absorbed_ref(
        repo, branch="work/absorbed", source=source, accepted=accepted, apply=True, blocked=True
    )
    assert (payload["verdict"], payload["required_gaps"]) == (
        "block",
        ["absorbed_ref_lease_revoke_failed", "lease_generation_stale:work/absorbed"],
    )
    assert git(repo, "branch", "--list", "work/absorbed") == ""
    assert observe_lease(state_database(repo), "work/absorbed").state == "expired"


def test_absorbed_ref_reads_unknown_when_the_revocation_commit_cannot_be_confirmed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A revocation whose commit may have landed is neither a refusal nor a retirement."""
    repo, source, accepted = absorbed_ref(tmp_path)
    acquire_lease(
        state_database(repo),
        lease=exact_lease(
            branch="work/absorbed", holder_ref="agent:test:case:holder", ttl_seconds=-60
        ),
    )

    def uncertain(*_args, **_kwargs):
        raise CommitUncertainError(BRANCH, sqlite3.OperationalError("disk I/O error"))

    monkeypatch.setattr(absorbed_lease, "revoke_lease", uncertain)
    payload = retire_absorbed_ref(
        repo, branch="work/absorbed", source=source, accepted=accepted, apply=True, blocked=True
    )
    assert (payload["verdict"], payload["state"], payload["required_gaps"]) == (
        "unknown",
        "unknown",
        ["absorbed_ref_lease_revoke_failed", "lease_commit_uncertain:work/absorbed"],
    )
    assert git(repo, "branch", "--list", "work/absorbed") == ""


def test_absorbed_ref_blocks_when_the_store_cannot_be_reached_after_the_deletion(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An operating system error at the store lookup is a blocked retirement, not an exception."""
    repo, source, accepted = absorbed_ref(tmp_path)
    acquire_lease(
        state_database(repo),
        lease=exact_lease(
            branch="work/absorbed", holder_ref="agent:test:case:holder", ttl_seconds=-60
        ),
    )

    def unreadable(_repo: Path) -> Path:
        raise OSError(13, "Permission denied")

    monkeypatch.setattr(absorbed_lease, "state_database", unreadable)
    payload = retire_absorbed_ref(
        repo, branch="work/absorbed", source=source, accepted=accepted, apply=True, blocked=True
    )
    assert (payload["verdict"], payload["state"], payload["required_gaps"]) == (
        "block",
        "blocked",
        ["absorbed_ref_lease_revoke_failed", "absorbed_ref_lease_revoke_failed:EACCES"],
    )
    assert git(repo, "branch", "--list", "work/absorbed") == ""
    assert observe_lease(state_database(repo), "work/absorbed").state == "expired"
