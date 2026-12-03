"""The rehearsal reader states one head's newest rehearsal from recorded forge answers."""

from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING

import ethos.adapters.process as process
from ethos.adapters.mutation.publication.rehearsal import observe_release_rehearsal
from tests.support.governed_repository import git

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

HEAD = "a" * 40
URL = "https://hub.test/team/repo"
# The verdict job's display name, as the workflow declares it and the forge lists it.
_VERDICT = "release rehearsal"
_WORDS = {"passed": "success", "failed": "failure", "running": "in_progress"}


def run_row(
    state: str,
    run: int = 7,
    head: str = HEAD,
    event: str = "workflow_dispatch",
    created: str = "2026-12-03T10:00:00Z",
    attempt: int = 1,
) -> dict[str, object]:
    """Return one run row of a commit as `gh run list` prints it with the reader's fields."""
    done = state != "running"
    return {
        "databaseId": run,
        "headSha": head,
        "status": "completed" if done else _WORDS["running"],
        "conclusion": _WORDS.get(state, state) if done else "",
        "event": event,
        "createdAt": created,
        "attempt": attempt,
    }


def job_row(state: str, name: str = _VERDICT) -> dict[str, object]:
    """Return one job row in a state, under the workflow's own job name."""
    done = state != "running"
    return {
        "name": name,
        "status": "completed" if done else _WORDS["running"],
        "conclusion": _WORDS.get(state, state) if done else "",
    }


def recorded_forge(
    monkeypatch: pytest.MonkeyPatch, answers: dict[str, object]
) -> list[tuple[str, ...]]:
    """Answer `gh` from recorded rows; return the provider commands that ran."""
    native, commands = process.run_command, []

    def provider_process(root, command, **kwargs):
        if command[0] != "gh":
            return native(root, command, **kwargs)
        assert (kwargs["stdin"], kwargs["timeout"]) == ("", 60)
        assert kwargs["env"]["GH_PROMPT_DISABLED"] == "1"
        assert URL in command
        commands.append(command)
        answer = answers["github"]
        if isinstance(answer, Exception):
            raise answer
        if isinstance(answer, subprocess.CompletedProcess):
            return answer
        runs, jobs = answer
        body = runs if "list" in command else {"jobs": jobs}
        return subprocess.CompletedProcess(command, 0, json.dumps(body), "")

    monkeypatch.setattr(process, "run_command", provider_process)
    return commands


def _peer(tmp_path: Path) -> Path:
    """Create one repository whose remote `forge` is the peer's web repository, once."""
    repo = tmp_path / "repo"
    repo.mkdir(exist_ok=True)
    if not (repo / ".git").exists():
        git(repo, "init", "-q", "-b", "dev")
        git(repo, "remote", "add", "forge", f"{URL}.git")
    return repo


def _observe(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answer: object) -> dict[str, object]:
    """Read the rehearsal of HEAD from one recorded answer."""
    recorded_forge(monkeypatch, {"github": answer})
    return observe_release_rehearsal(_peer(tmp_path), "forge", "github", HEAD)


def test_the_newest_rehearsal_passed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A dispatched run whose verdict job succeeded is the head's rehearsal, named with its run."""
    commands = recorded_forge(monkeypatch, {"github": ([run_row("passed")], [job_row("passed")])})
    observed = observe_release_rehearsal(_peer(tmp_path), "forge", "github", HEAD)
    assert (observed["state"], observed["head"]) == ("passed", HEAD)
    assert (observed["run"], observed["attempt"]) == ("7", 1)
    # One listing names the exact commit; one read of the run's jobs names the verdict.
    assert HEAD in commands[0]
    assert len(commands) == 2


def test_a_newer_failed_rehearsal_decides_over_an_older_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The newest dispatched run that ran the verdict job decides, whatever an older one said."""
    answer = (
        [
            run_row("failed", run=9, created="2026-12-03T12:00:00Z"),
            run_row("passed", run=8, created="2026-12-03T10:00:00Z"),
        ],
        [job_row("failed")],
    )
    observed = _observe(tmp_path, monkeypatch, answer)
    assert (observed["state"], observed["run"]) == ("failed", "9")


def test_no_dispatched_run_is_missing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A head with no run, or only push runs, holds no rehearsal: `missing`, never a pass."""
    for rows in ([], [run_row("passed", event="push")]):
        observed = _observe(tmp_path, monkeypatch, (rows, []))
        assert (observed["state"], observed["run"], observed["attempt"]) == (
            "missing",
            None,
            None,
        )


def test_a_dispatched_run_without_the_verdict_job_is_not_the_rehearsal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A dispatch that never ran the verdict job is skipped; the next newest holds the verdict."""
    answer = (
        [
            run_row("passed", run=9, created="2026-12-03T12:00:00Z"),
            run_row("passed", run=8, created="2026-12-03T10:00:00Z"),
        ],
        [job_row("passed", name="hosted checks")],
    )
    commands = recorded_forge(monkeypatch, {"github": answer})
    observed = observe_release_rehearsal(_peer(tmp_path), "forge", "github", HEAD)
    assert (observed["state"], observed["run"]) == ("missing", None)
    # One listing and one job read per dispatched run inspected; neither answer held the verdict.
    assert len(commands) == 3
    # The same answer with the verdict on the newest run states that run.
    answer = ([run_row("passed", run=9), run_row("passed", run=8)], [job_row("passed")])
    observed = _observe(tmp_path, monkeypatch, answer)
    assert (observed["state"], observed["run"]) == ("passed", "9")


def test_a_skipped_verdict_job_is_not_the_rehearsal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The verdict job skips in a dispatch that names no head; that run is no rehearsal."""
    answer = (
        [
            run_row("passed", run=9, created="2026-12-03T12:00:00Z"),
            run_row("failed", run=8, created="2026-12-03T10:00:00Z"),
        ],
        [job_row("skipped")],
    )
    commands = recorded_forge(monkeypatch, {"github": answer})
    observed = observe_release_rehearsal(_peer(tmp_path), "forge", "github", HEAD)
    assert (observed["state"], observed["run"]) == ("missing", None)
    # One listing and one job read per dispatched run inspected; both verdicts skipped.
    assert len(commands) == 3


def test_a_running_dispatch_is_running(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A dispatched run of the head that has not concluded states `running`; jobs tell little."""
    commands = recorded_forge(monkeypatch, {"github": ([run_row("running", run=9)], [])})
    observed = observe_release_rehearsal(_peer(tmp_path), "forge", "github", HEAD)
    assert (observed["state"], observed["run"]) == ("running", "9")
    # No job read: an unconcluded dispatch cannot yet tell whether it is a rehearsal.
    assert len(commands) == 1


def test_a_second_attempt_is_read_and_named(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A re-run is read as the run's newest attempt, and the member names the attempt."""
    answer = ([run_row("passed", run=7, attempt=2)], [job_row("passed")])
    observed = _observe(tmp_path, monkeypatch, answer)
    assert (observed["state"], observed["run"], observed["attempt"]) == (
        "passed",
        "7",
        2,
    )


def test_a_full_page_is_unknown(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A full page may hide the newest run; the answer states nothing."""
    rows = [run_row("passed", run=index) for index in range(1, 101)]
    observed = _observe(tmp_path, monkeypatch, (rows, []))
    assert (observed["state"], observed["reason"]) == (
        "unknown",
        "provider_answer_unusable",
    )


def test_a_row_of_another_commit_is_unknown(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A row that names another commit is not this head's answer."""
    observed = _observe(tmp_path, monkeypatch, ([run_row("passed", head="b" * 40)], []))
    assert (observed["state"], observed["reason"]) == (
        "unknown",
        "provider_answer_unusable",
    )


def test_a_row_without_a_usable_creation_time_is_unknown(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A row whose creation time is absent or not ISO 8601 cannot order the head's runs."""
    row = run_row("passed")
    del row["createdAt"]
    observed = _observe(tmp_path, monkeypatch, ([row], [job_row("passed")]))
    assert (observed["state"], observed["reason"]) == (
        "unknown",
        "provider_answer_unusable",
    )
    observed = _observe(tmp_path, monkeypatch, ([run_row("passed", created="yesterday")], []))
    assert (observed["state"], observed["reason"]) == (
        "unknown",
        "provider_answer_unusable",
    )


def test_an_unknown_word_is_unknown(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A status or conclusion outside the reader's table states nothing."""
    observed = _observe(tmp_path, monkeypatch, ([run_row("reviewing")], []))
    assert (observed["state"], observed["reason"]) == (
        "unknown",
        "provider_answer_unusable",
    )


def test_a_refused_call_is_unknown_and_names_the_failed_query(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A refused, late or absent CLI answer states nothing and carries no stderr."""
    denied = subprocess.CompletedProcess((), 1, "", "authentication required")
    observed = _observe(tmp_path, monkeypatch, denied)
    assert (observed["state"], observed["reason"]) == (
        "unknown",
        "provider_query_failed",
    )
    assert "authentication" not in json.dumps(observed)
    action = observed["next_action"]
    assert action.split()[0] == "gh"
    assert HEAD in action
