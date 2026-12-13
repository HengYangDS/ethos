"""Shared linked-lane Lease fixtures for the lane Lease tests."""

import pytest

import ethos.adapters.mutation.lane_lifecycle.lease.operation as lease_operation
import ethos.adapters.mutation.lane_lifecycle.lease.takeover as lease_takeover
import ethos.adapters.store.state.lease.lifecycle.transitions as lease_storage
from ethos.adapters.store.state.schema import state_database
from tests.support.governed_repository import SOURCE_HOLDER
from tests.support.governed_repository import git
from tests.support.governed_repository import init_repo_with_candidate
from tests.support.lifecycle_cases import BINDING
from tests.support.lifecycle_cases import observe_session
from tests.support.lifecycle_cases import strict_lease


@pytest.fixture
def lease_context(tmp_path, monkeypatch):
    """Exercise repository observations and Lease mutations against one real linked lane."""
    repo, _candidate = init_repo_with_candidate(tmp_path)
    root = tmp_path / "owned"
    git(repo, "worktree", "add", "-b", "work/example", str(root), "dev")
    database = state_database(root)
    # The Lease binds the session BINDING names, and the caller is that session.
    observe_session(monkeypatch, BINDING.session_id)
    acquired = lease_storage.acquire_lease(
        database, lease=strict_lease(holder=SOURCE_HOLDER, holder_binding=BINDING)
    )
    monkeypatch.setenv("ETHOS_ACTOR", SOURCE_HOLDER)
    for module in (lease_operation, lease_takeover):
        monkeypatch.setattr(module, "minted_binding", lambda: BINDING)
    return root, database, acquired
