"""Shared retirement setup: an owned divergent lane, and cases read on the declared basis."""

import pytest

from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_lease
from ethos.adapters.store.state.schema import state_database
from tests.support.governed_repository import adopted_repository
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import exact_lease
from tests.support.governed_repository import git
from tests.support.lifecycle_cases import observe_session


@pytest.fixture
def divergent_lane(tmp_path, monkeypatch):
    repo, _head = adopted_repository(tmp_path)
    lane = tmp_path / "repo-work-abandon"
    git(repo, "worktree", "add", "-b", "work/abandon", str(lane), "dev")
    for root, name in ((repo, "accepted"), (lane, "abandoned")):
        (root / f"{name}.txt").write_text(f"{name}\n", encoding="utf-8")
        commit_fixture(root, f"advance {name} independently")
    actor = "agent:test:case:abandonment-recovery"
    acquire_lease(state_database(repo), lease=exact_lease(branch="work/abandon", holder_ref=actor))
    monkeypatch.setenv("ETHOS_ACTOR", actor)
    return repo, lane


@pytest.fixture
def declared_identity(monkeypatch: pytest.MonkeyPatch) -> None:
    """Read a case on the declared basis: the lineage is pinned to one without a runtime.

    Pinning the lineage, not the identity, keeps every reader of it on the declared basis,
    whichever host runs the suite.
    """
    observe_session(monkeypatch, None)
