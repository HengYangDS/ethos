"""Commit-range admission fetches an absent remote head only when it can use the answer."""

import subprocess

import ethos.application.hook.admission as admission
from ethos.adapters.repo.git import run_git
from ethos.application.hook.admission import admit_commit_range
from ethos.contracts.operations.hook import CommitRangeRequest
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.unit.adapters.repo.commit.support import commit_named


def _clone_with_later(tmp_path):
    origin = init_git_repo(tmp_path / "origin")
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "--quiet", str(origin), str(clone)], check=True)
    return clone, git(clone, "rev-parse", "HEAD"), commit_named(origin, "fix: later", "later")


def _fetch_request(head, remote_head):
    return CommitRangeRequest(
        target_ref="refs/heads/main",
        proposed_head=head,
        remote_head=remote_head,
        remote="origin",
        fetch_remote_head=True,
        authorize=True,
    )


def test_fetch_remote_head_skips_an_empty_or_present_revision(tmp_path, monkeypatch):
    """An empty revision and an object already present reach no remote."""
    calls = []
    monkeypatch.setattr(admission, "run_network_git", lambda *args, **_options: calls.append(args))
    clone, head, later = _clone_with_later(tmp_path)
    admit_commit_range(clone, _fetch_request(head, ""))
    admit_commit_range(clone, _fetch_request(head, head))
    assert calls == []
    missing = run_git(clone, "cat-file", "-e", f"{later}^{{commit}}", check=False)
    assert missing.returncode != 0


def test_fetch_remote_head_leaves_an_unanswered_fetch_to_the_report(tmp_path, monkeypatch):
    """A fetch that times out leaves the absent object to the report's unreadable gap."""

    def stall(*_args, **_options):
        command = "git fetch"
        raise subprocess.TimeoutExpired(command, 1)

    clone, head, later = _clone_with_later(tmp_path)
    monkeypatch.setattr(admission, "run_network_git", stall)
    result = admit_commit_range(clone, _fetch_request(head, later))
    assert result.verdict != "pass"
    assert f"commit_range_remote_unreadable:{later}" in result.required_gaps
    missing = run_git(clone, "cat-file", "-e", f"{later}^{{commit}}", check=False)
    assert missing.returncode != 0
