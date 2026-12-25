"""An expired Lease row whose Work Lane ref is absent is revoked by exact coordinates."""

import shlex
import sqlite3
from contextlib import closing
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.mutation.lane_lifecycle.lease.revoke as lease_revoke
import ethos.adapters.store.state.lease.lifecycle.effects as lease_effects
from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_lease
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.adapters.store.state.schema import state_database
from tests.support.ethos_cli_runner import run_ethos
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.governed_repository import adopted_repository
from tests.support.governed_repository import exact_lease
from tests.support.governed_repository import git
from tests.support.lifecycle_cases import BINDING
from tests.support.lifecycle_cases import uncertain_commit

if TYPE_CHECKING:
    from pathlib import Path

HOLDER = "agent:test:case:holder"
BRANCH = "work/gone"


def _expired_row(repo: Path, branch: str = "work/gone") -> dict[str, object]:
    fresh = exact_lease(branch=branch, holder_ref=HOLDER, ttl_seconds=-60)
    lease = fresh.model_copy(update={"holder_binding": BINDING})
    acquire_lease(state_database(repo), lease=lease)
    return {
        "branch": branch,
        "holder_ref": HOLDER,
        "generation": lease.generation,
        "expires_at": lease.expires_at.isoformat(),
    }


def _rows(repo: Path, lane_ref: str) -> tuple[int, int]:
    """Count the row and its binding: the two rows one Lease generation keeps."""
    with closing(sqlite3.connect(state_database(repo))) as connection:
        counts = (
            connection.execute("select count(*) from leases where lane_ref = ?", (lane_ref,)),
            connection.execute(
                "select count(*) from lease_bindings where lane_ref = ?", (lane_ref,)
            ),
        )
        return tuple(int(count.fetchone()[0]) for count in counts)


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
    other = _expired_row(repo, branch="work/other")
    git(repo, "branch", "work/kept", "dev")
    before = git(repo, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads")
    planned = _revoke(repo, coordinates)
    assert (planned["verdict"], planned["state"], planned["required_gaps"]) == (
        "pass",
        "planned",
        [],
    )
    assert _rows(repo, "work/gone") == (1, 1)
    applied = _revoke(repo, coordinates, apply=True)
    assert (applied["verdict"], applied["state"], applied["required_gaps"]) == (
        "pass",
        "revoked",
        [],
    )
    assert observe_lease(state_database(repo), "work/gone").state == "missing"
    # Only that row and its binding are gone: no ref moved and the other row stands.
    assert _rows(repo, "work/gone") == (0, 0)
    assert observe_lease(state_database(repo), "work/other").state == "expired"
    assert _rows(repo, "work/other") == (1, 1)
    assert git(repo, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads") == before
    assert _revoke(repo, other, apply=True)["state"] == "revoked"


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
    assert (planned["next"]["form"], planned["next"]["destructive"]) == (
        "lane.lease.revoke.apply",
        True,
    )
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


def test_a_store_that_cannot_be_read_is_refused_before_anything_is_deleted(
    tmp_path: Path, monkeypatch
) -> None:
    repo, _head = adopted_repository(tmp_path)
    coordinates = _expired_row(repo)

    def locked(*_args, **_kwargs):
        message = "database is locked"
        raise sqlite3.OperationalError(message)

    monkeypatch.setattr(lease_revoke, "leases_by_branch", locked)
    blocked = _revoke(repo, coordinates, apply=True, blocked=True)
    assert (blocked["verdict"], blocked["state"], blocked["required_gaps"]) == (
        "block",
        "blocked",
        ["lease_store_unavailable:work/gone"],
    )
    assert blocked["diagnostics"] == [{"kind": "store_unavailable", "message": "OperationalError"}]
    assert _rows(repo, "work/gone") == (1, 1)


def test_a_commit_that_cannot_be_confirmed_reads_unknown(tmp_path: Path, monkeypatch) -> None:
    """The real store path: its commit cannot be confirmed, so the report claims neither side."""
    repo, _head = adopted_repository(tmp_path)
    coordinates = _expired_row(repo)

    monkeypatch.setattr(lease_effects, "commit_or_uncertain", uncertain_commit)
    unknown = _revoke(repo, coordinates, apply=True, blocked=True)
    assert (unknown["verdict"], unknown["state"], unknown["required_gaps"]) == (
        "unknown",
        "unknown",
        ["lease_commit_uncertain:work/gone"],
    )
    assert unknown["diagnostics"] == [{"kind": "store_unavailable", "message": "OperationalError"}]
    assert unknown["data"]["lease"] == {}
    assert observe_lease(state_database(repo), "work/gone").state == "expired"


def test_a_row_the_store_cannot_read_is_refused(tmp_path: Path) -> None:
    repo, _head = adopted_repository(tmp_path)
    coordinates = _expired_row(repo)
    with closing(sqlite3.connect(state_database(repo))) as connection:
        connection.execute(
            "update leases set expires_at = ? where lane_ref = ?", ("not-a-timestamp", BRANCH)
        )
        connection.commit()
    blocked = _revoke(repo, coordinates, apply=True, blocked=True)
    assert blocked["required_gaps"] == ["work_lane_lease_unknown:work/gone"]


@pytest.mark.parametrize(
    ("change", "gaps"),
    [
        ({"holder_ref": "bogus"}, ["holder_ref_invalid"]),
        ({"generation": 0}, ["lease_coordinates_required"]),
        ({"branch": ""}, ["lease_coordinates_required"]),
        ({"expires_at": ""}, ["lease_coordinates_required"]),
        (
            {"holder_ref": "bogus", "generation": 0},
            ["holder_ref_invalid", "lease_coordinates_required"],
        ),
    ],
)
def test_coordinates_that_name_no_generation_are_refused_by_their_codes(
    tmp_path: Path, change: dict[str, object], gaps: list[str]
) -> None:
    """One refusal names every code the coordinates break, and deletes nothing."""
    repo, _head = adopted_repository(tmp_path)
    coordinates = _expired_row(repo)
    blocked = _revoke(repo, coordinates | change, apply=True, blocked=True)
    assert (blocked["verdict"], blocked["state"], blocked["required_gaps"]) == (
        "block",
        "blocked",
        gaps,
    )
    assert observe_lease(state_database(repo), "work/gone").state == "expired"
