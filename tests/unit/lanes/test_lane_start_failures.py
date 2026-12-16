"""How a failed Work Lane start reports a refusal, an unconfirmed outcome, or a defect."""

import traceback

import pytest

import ethos.adapters.mutation.lane_lifecycle.start as lane_start
import ethos.adapters.mutation.lane_lifecycle.start_compensate as lane_start_compensate
import ethos.adapters.store.state.lease.projection as lease_projection
from ethos.adapters.repo.git import GIT_PROCESS_TIMED_OUT
from ethos.adapters.repo.git import GitExecutionError
from tests.support.lane_start_case import REFUSAL
from tests.support.lane_start_case import observe_start_state
from tests.support.lane_start_case import refuse_start
from tests.support.lifecycle_cases import refuse_store_write


def test_an_unconfirmed_git_effect_reads_unknown_not_a_block(start_case, monkeypatch):
    """A Git effect that timed out may have landed, so its report is unknown with no store note."""
    _repo, _candidate, _target, start = start_case

    def timed_out(*_args, **_kwargs):
        raise GitExecutionError(GIT_PROCESS_TIMED_OUT, reason="timeout")

    monkeypatch.setattr(lane_start, "create_started_ref", timed_out)
    report = start(apply=True)
    assert (report["verdict"], report["state"]) == ("unknown", "blocked")
    assert report["required_gaps"] == [GIT_PROCESS_TIMED_OUT]
    assert report["ref_state"] == "absent"
    assert "diagnostics" not in report


def test_a_prose_runtime_error_is_compensated_and_raised_as_a_defect(start_case, monkeypatch):
    """A failure whose message names no registered code is a defect: rolled back, then raised."""
    repo, _candidate, target, start = start_case

    def defect(*_args, **_kwargs):
        message = "unexpected internal state"
        raise RuntimeError(message)

    monkeypatch.setattr(lane_start, "acquire_lease", defect)
    with pytest.raises(RuntimeError, match="unexpected internal state") as caught:
        start(apply=True)
    # The defect is raised from the caller's except clause by a bare raise, so the frames from
    # the original raise site survive for the reader who debugs it. An explicit `raise error`
    # inside the helper also keeps the original frames but adds the helper and a second caller
    # frame (verified on this interpreter), so their absence is what pins the bare raise.
    names = [frame.name for frame in traceback.extract_tb(caught.value.__traceback__)]
    assert "defect" in names
    assert "_failed_start" not in names
    assert observe_start_state(repo, target) == ("", False, None)


def test_a_prose_value_error_is_compensated_and_raised_as_a_defect(start_case, monkeypatch):
    """A `ValueError` whose message names no registered code is a defect, not a refusal."""
    repo, _candidate, target, start = start_case

    def defect(*_args, **_kwargs):
        message = "unexpected internal state"
        raise ValueError(message)

    monkeypatch.setattr(lane_start, "acquire_lease", defect)
    with pytest.raises(ValueError, match="unexpected internal state"):
        start(apply=True)
    assert observe_start_state(repo, target) == ("", False, None)


def test_an_os_error_is_named_by_its_errno_without_its_path(start_case, monkeypatch):
    """An operating system failure blocks under its errno; the path it carries stays out."""
    _repo, _candidate, _target, start = start_case

    def missing(*_args, **_kwargs):
        raise FileNotFoundError(2, "No such file or directory", "/nonexistent/private/path")

    monkeypatch.setattr(lane_start, "create_started_ref", missing)
    report = start(apply=True)
    assert (report["verdict"], report["required_gaps"]) == (
        "block",
        ["lane_start_failed:ENOENT"],
    )


def test_a_compensation_store_failure_never_replaces_the_original_refusal(start_case, monkeypatch):
    """A store error raised while compensating becomes a cleanup gap, not an escaping failure."""
    _repo, _candidate, _target, start = start_case

    monkeypatch.setattr(lane_start, "install_hook_launchers", refuse_start)
    monkeypatch.setattr(lane_start_compensate, "revoke_lease", refuse_store_write)
    report = start(apply=True)
    assert (report["verdict"], report["required_gaps"]) == (
        "block",
        [REFUSAL, "lane_start_lease_cleanup_failed"],
    )


def test_an_unreadable_store_reads_unknown_in_the_failure_report(start_case, monkeypatch):
    """The failure report's own Lease read names an unreadable store unknown, not an exception."""
    _repo, _candidate, _target, start = start_case

    monkeypatch.setattr(lease_projection, "observe_lease", refuse_store_write)
    monkeypatch.setattr(lane_start, "install_hook_launchers", refuse_start)
    report = start(apply=True)
    assert (report["verdict"], report["lease_state"]) == ("block", "unknown")
    assert report["required_gaps"] == [REFUSAL]


def test_a_store_that_names_its_refusal_keeps_that_code(start_case, monkeypatch):
    """A Lease read the store refuses under its own code hands that code to the report."""
    _repo, _candidate, _target, start = start_case

    def migration_required(_database, _branch):
        message = "state_schema_migration_required"
        raise RuntimeError(message)

    monkeypatch.setattr(lease_projection, "observe_lease", migration_required)
    monkeypatch.setattr(lane_start, "install_hook_launchers", refuse_start)
    report = start(apply=True)
    assert (report["verdict"], report["lease_state"]) == ("block", "unknown")
    assert report["required_gaps"] == [REFUSAL, "state_schema_migration_required"]


def test_a_store_refusal_of_the_lease_write_names_lane_start_state_unavailable(
    start_case, monkeypatch
):
    """A locked store at Lease acquisition is a refusal naming its condition, not a traceback."""
    repo, _candidate, target, start = start_case

    monkeypatch.setattr(lane_start, "acquire_lease", refuse_store_write)
    report = start(apply=True)
    assert (report["verdict"], report["state"]) == ("block", "blocked")
    assert report["required_gaps"] == ["lane_start_state_unavailable"]
    assert report["diagnostics"] == [{"kind": "store_unavailable", "message": "OperationalError"}]
    assert observe_start_state(repo, target) == ("", False, None)


def test_a_defect_keeps_its_compensation_residue_as_a_note(start_case, monkeypatch):
    """A defect raises as itself, and a compensation that failed is noted on it, not dropped."""
    _repo, _candidate, _target, start = start_case

    def defect(_root):
        message = "unexpected internal state"
        raise RuntimeError(message)

    monkeypatch.setattr(lane_start, "install_hook_launchers", defect)
    monkeypatch.setattr(lane_start_compensate, "revoke_lease", refuse_store_write)
    with pytest.raises(RuntimeError, match="unexpected internal state") as caught:
        start(apply=True)
    assert caught.value.__notes__ == ["compensation left lane_start_lease_cleanup_failed"]


def test_a_compensation_that_timed_out_reads_unknown_not_the_step_code(start_case, monkeypatch):
    """A cleanup step whose Git effect timed out leaves the rollback unconfirmed."""
    _repo, _candidate, _target, start = start_case

    def timed_out(*_args, **_kwargs):
        raise GitExecutionError(GIT_PROCESS_TIMED_OUT, reason="timeout")

    monkeypatch.setattr(lane_start, "install_hook_launchers", refuse_start)
    monkeypatch.setattr(lane_start_compensate, "_delete_started_ref", timed_out)
    report = start(apply=True)
    assert (report["verdict"], report["state"]) == ("unknown", "blocked")
    assert report["required_gaps"] == [REFUSAL, "lane_start_ref_cleanup_failed"]
