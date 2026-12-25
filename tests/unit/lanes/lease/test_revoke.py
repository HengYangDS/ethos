"""An expired Lease row whose Work Lane ref is absent is revoked by exact coordinates."""

import shlex
import sqlite3
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.mutation.lane_lifecycle.lease.revoke as lease_revoke
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_lease
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.adapters.store.state.schema import state_database
from tests.support.ethos_cli_runner import run_ethos
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.governed_repository import adopted_repository
from tests.support.governed_repository import exact_lease
from tests.support.governed_repository import git

if TYPE_CHECKING:
    from pathlib import Path

HOLDER = "agent:test:case:holder"
BRANCH = "work/gone"


def _expired_row(repo: Path, branch: str = "work/gone") -> dict[str, object]:
    lease = exact_lease(branch=branch, holder_ref=HOLDER, ttl_seconds=-60)
    acquire_lease(state_database(repo), lease=lease)
    return {
        "branch": branch,
        "holder_ref": HOLDER,
        "generation": lease.generation,
        "expires_at": lease.expires_at.isoformat(),
    }


def _revoke(
    root: Path,
    coordinates: dict[str, object],
    *,
    apply: bool = False,
    blocked: bool = False,
) -> dict[str, object]:
    command = run_ethos_blocked if blocked else run_ethos
    return command(
        "lane",
        "lease",
        "revoke",
        "--branch",
        str(coordinates["branch"]),
        "--holder-ref",
        str(coordinates["holder_ref"]),
        "--generation",
        str(coordinates["generation"]),
        "--expires-at",
        str(coordinates["expires_at"]),
        "--root",
        root.as_posix(),
        *(("--apply",) if apply else ()),
        "--json",
        cwd=root,
    )


def test_an_expired_row_without_ref_is_revoked_by_exact_coordinates(
    tmp_path: Path,
) -> None:
    repo, _head = adopted_repository(tmp_path)
    coordinates = _expired_row(repo)
    planned = _revoke(repo, coordinates)
    assert (planned["verdict"], planned["state"], planned["required_gaps"]) == (
        "pass",
        "planned",
        [],
    )
    applied = _revoke(repo, coordinates, apply=True)
    assert (applied["verdict"], applied["state"], applied["required_gaps"]) == (
        "pass",
        "revoked",
        [],
    )
    assert observe_lease(state_database(repo), "work/gone").state == "missing"


@pytest.mark.parametrize(
    ("change", "gap"),
    [
        ({"generation": 2}, "lease_generation_stale:work/gone"),
        ({"holder_ref": "agent:test:case:other"}, "lease_generation_stale:work/gone"),
    ],
)
def test_stale_coordinates_do_not_delete_the_row(
    tmp_path: Path, change: dict[str, object], gap: str
) -> None:
    repo, _head = adopted_repository(tmp_path)
    coordinates = _expired_row(repo)
    blocked = _revoke(repo, coordinates | change, apply=True, blocked=True)
    assert blocked["required_gaps"] == [gap]
    assert observe_lease(state_database(repo), "work/gone").state == "expired"


def test_a_row_whose_branch_exists_is_refused(tmp_path: Path) -> None:
    repo, _head = adopted_repository(tmp_path)
    git(repo, "branch", "work/gone", "dev")
    coordinates = _expired_row(repo)
    blocked = _revoke(repo, coordinates, apply=True, blocked=True)
    assert blocked["required_gaps"] == ["lease_revoke_ref_present:work/gone"]
    assert observe_lease(state_database(repo), "work/gone").state == "expired"


def test_a_live_and_a_missing_row_are_refused(tmp_path: Path) -> None:
    repo, _head = adopted_repository(tmp_path)
    live = exact_lease(branch="work/live", holder_ref=HOLDER)
    acquire_lease(state_database(repo), lease=live)
    live_coordinates = {
        "branch": "work/live",
        "holder_ref": HOLDER,
        "generation": live.generation,
        "expires_at": live.expires_at.isoformat(),
    }
    held = _revoke(repo, live_coordinates, blocked=True)
    assert held["required_gaps"] == ["lease_not_expired:work/live"]
    missing = _revoke(repo, live_coordinates | {"branch": "work/missing"}, blocked=True)
    assert missing["required_gaps"] == ["work_lane_missing_lease:work/missing"]


def test_a_non_accepted_root_is_refused(tmp_path: Path) -> None:
    repo, _head = adopted_repository(tmp_path)
    coordinates = _expired_row(repo)
    lane = tmp_path / "lane"
    git(repo, "worktree", "add", "-b", "work/other", lane.as_posix(), "dev")
    blocked = _revoke(lane, coordinates, apply=True, blocked=True)
    assert blocked["required_gaps"] == ["lease_revoke_requires_accepted_root"]
    assert observe_lease(state_database(repo), "work/gone").state == "expired"


def test_a_passing_preview_names_the_apply_that_revokes(tmp_path: Path) -> None:
    repo, _head = adopted_repository(tmp_path)
    coordinates = _expired_row(repo)
    planned = _revoke(repo, coordinates)
    assert planned["next_action"] == shlex.join(
        [
            "ethos",
            "lane",
            "lease",
            "revoke",
            "--generation",
            str(coordinates["generation"]),
            "--expires-at",
            str(coordinates["expires_at"]),
            "--branch",
            "work/gone",
            "--holder-ref",
            HOLDER,
            "--root",
            repo.as_posix(),
            "--apply",
        ]
    )


def test_a_refusal_at_the_effect_names_its_own_gap(tmp_path: Path, monkeypatch) -> None:
    repo, _head = adopted_repository(tmp_path)
    coordinates = _expired_row(repo)

    def stale(*_args, **_kwargs):
        message = "lease_generation_stale:work/gone"
        raise ValueError(message)

    monkeypatch.setattr(lease_revoke, "revoke_lease", stale)
    blocked = _revoke(repo, coordinates, apply=True, blocked=True)
    assert (blocked["verdict"], blocked["state"], blocked["required_gaps"]) == (
        "block",
        "blocked",
        ["lease_generation_stale:work/gone"],
    )
    assert blocked["data"]["lease"] == {}


def test_a_store_that_cannot_take_the_write_is_refused_with_its_bounded_cause(
    tmp_path: Path, monkeypatch
) -> None:
    repo, _head = adopted_repository(tmp_path)
    coordinates = _expired_row(repo)

    def locked(*_args, **_kwargs):
        message = "database is locked"
        raise sqlite3.OperationalError(message)

    monkeypatch.setattr(lease_revoke, "revoke_lease", locked)
    blocked = _revoke(repo, coordinates, apply=True, blocked=True)
    assert (blocked["verdict"], blocked["required_gaps"]) == (
        "block",
        ["lease_store_unavailable:work/gone"],
    )
    assert blocked["diagnostics"] == [{"kind": "store_unavailable", "message": "OperationalError"}]
    assert observe_lease(state_database(repo), "work/gone").state == "expired"


def test_a_commit_that_cannot_be_confirmed_reads_unknown(tmp_path: Path, monkeypatch) -> None:
    repo, _head = adopted_repository(tmp_path)
    coordinates = _expired_row(repo)

    def uncertain(*_args, **_kwargs):
        message = "disk I/O error"
        raise CommitUncertainError(BRANCH, sqlite3.OperationalError(message))

    monkeypatch.setattr(lease_revoke, "revoke_lease", uncertain)
    unknown = _revoke(repo, coordinates, apply=True, blocked=True)
    assert (unknown["verdict"], unknown["state"], unknown["required_gaps"]) == (
        "unknown",
        "unknown",
        ["lease_commit_uncertain:work/gone"],
    )
    assert unknown["diagnostics"] == [{"kind": "store_unavailable", "message": "OperationalError"}]
    assert unknown["data"]["lease"] == {}
