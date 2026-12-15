"""Fixtures every lane test in this directory shares."""

from functools import partial

import pytest

import ethos.adapters.mutation.lane_lifecycle.start as lane_start
from tests.support.governed_repository import init_repo_with_candidate
from tests.support.lane_start_case import BRANCH
from tests.support.lane_start_case import COMMAND
from tests.support.lane_start_case import HOLDER
from tests.support.lane_start_case import StartClock
from tests.support.lifecycle_cases import BINDING
from tests.support.lifecycle_cases import observe_session


@pytest.fixture
def start_case(tmp_path, monkeypatch):
    """Keep native Git/Lease effects while isolating package supply and the lane date."""
    repo, candidate = init_repo_with_candidate(tmp_path)
    target = repo.parent / f"{repo.name}-worktrees" / BRANCH.removeprefix("work/")
    monkeypatch.setattr(lane_start, "datetime", StartClock)
    monkeypatch.setattr(lane_start, "require_runtime_wheel_provenance", lambda: None)
    monkeypatch.setattr(lane_start, "runtime_command", lambda _root: COMMAND)
    monkeypatch.setattr(lane_start, "install_hook_launchers", lambda _root: {"state": "current"})
    monkeypatch.setattr(lane_start, "minted_binding", lambda: BINDING)
    # The process that starts, resumes and re-enters is the session this test mints for: its
    # declared actor is the ref it starts under, and its lineage is the binding it mints.
    monkeypatch.setenv("ETHOS_ACTOR", HOLDER)
    observe_session(monkeypatch, BINDING.session_id)
    start = partial(
        lane_start.start_work_lane,
        root=repo,
        name="feature",
        path=target,
        holder_ref=HOLDER,
    )
    return repo, candidate, target, start
