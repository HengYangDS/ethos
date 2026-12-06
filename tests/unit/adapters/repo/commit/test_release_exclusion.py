"""Exercise the release line that a new proposal ref may exclude from its range."""

from typing import TYPE_CHECKING
from typing import cast

import pytest

from ethos.adapters.repo.git_object import zero_oid
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.unit.adapters.repo.commit.test_admission import _commit
from tests.unit.adapters.repo.commit.test_admission import _policy_text
from tests.unit.adapters.repo.commit.test_admission import _report

if TYPE_CHECKING:
    from pathlib import Path


def _forge_release_line(
    repo: Path, *, subjects: tuple[str, ...], remote_name: str = "origin"
) -> str:
    """Commit a forge-advanced release line, publish it, and carry it on dev."""
    git(repo, "checkout", "-b", "forge-line")
    for index, subject in enumerate(subjects):
        _commit(repo, subject, f"release-{index}", policy=_policy_text() if index == 0 else None)
    head = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", f"refs/remotes/{remote_name}/main", head)
    git(repo, "checkout", "dev")
    git(repo, "merge", "--ff-only", "forge-line")
    return head


def _creation_report(repo: Path, proposed: str) -> dict[str, object]:
    return _report(
        repo, proposed=proposed, remote=zero_oid(repo), target="refs/heads/proposal/feature"
    )


@pytest.mark.parametrize("remote_name", ["origin", "upstream"])
def test_new_proposal_ref_excludes_commits_published_on_the_release_branch(
    tmp_path: Path, remote_name: str
) -> None:
    """A new proposal ref is not judged on history the declared remote already publishes."""
    repo = init_git_repo(tmp_path / remote_name)
    baseline = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", f"refs/remotes/{remote_name}/dev", baseline)
    _forge_release_line(
        repo, subjects=("fix: declare policy", "backport: release ci fix"), remote_name=remote_name
    )
    lane = _commit(repo, "fix: lane work", "lane")

    report = _report(
        repo,
        proposed=lane,
        remote=zero_oid(repo),
        target="refs/heads/proposal/feature",
        remote_name=remote_name,
    )

    assert report["verdict"] == "pass"
    assert report["state"] == "admitted"
    assert report["baseline_source"] == "declared_remote_accepted_ref"
    assert report["revisions"] == [lane]


def test_new_non_proposal_ref_keeps_the_whole_range(tmp_path: Path) -> None:
    """The exclusion belongs to a new proposal ref; another new ref is fully enforced."""
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", "refs/remotes/origin/dev", baseline)
    release = _forge_release_line(
        repo, subjects=("fix: declare policy", "backport: release ci fix")
    )
    lane = _commit(repo, "fix: lane work", "lane")

    report = _report(
        repo,
        proposed=lane,
        remote=zero_oid(repo),
        target="refs/heads/topic",
        trusted_baseline=baseline,
    )

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [f"commit_subject_invalid:{release}:backport: release ci fix"]


def test_lane_commit_in_the_same_range_is_still_refused(tmp_path: Path) -> None:
    """The exclusion is reachability from the release branch, not a pass for the range."""
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", "refs/remotes/origin/dev", baseline)
    _forge_release_line(repo, subjects=("fix: declare policy", "backport: release ci fix"))
    lane = _commit(repo, "invalid lane subject", "lane")

    report = _creation_report(repo, lane)

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [f"commit_subject_invalid:{lane}:invalid lane subject"]


def test_commit_on_no_ref_of_the_remote_is_still_enforced(tmp_path: Path) -> None:
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", "refs/remotes/origin/dev", baseline)
    _forge_release_line(repo, subjects=("fix: declare policy", "fix: release ci fix"))
    git(repo, "checkout", "-b", "local-line")
    local = _commit(repo, "invalid unpublished", "local")
    git(repo, "checkout", "dev")

    report = _creation_report(repo, local)

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [f"commit_subject_invalid:{local}:invalid unpublished"]
    assert report["revisions"] == [local]


@pytest.mark.parametrize("case", ["absent", "unreadable"])
def test_absent_or_unreadable_release_branch_enforces_the_whole_range(
    tmp_path: Path, case: str
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    baseline = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", "refs/remotes/origin/dev", baseline)
    release = _forge_release_line(
        repo, subjects=("fix: declare policy", "backport: release ci fix")
    )
    lane = _commit(repo, "fix: lane work", "lane")
    if case == "absent":
        git(repo, "update-ref", "-d", "refs/remotes/origin/main")
    else:
        git(repo, "update-ref", "refs/remotes/origin/main", git(repo, "rev-parse", "HEAD^{tree}"))

    report = _creation_report(repo, lane)

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [f"commit_subject_invalid:{release}:backport: release ci fix"]


def test_existing_proposal_ref_keeps_the_accepted_range(tmp_path: Path) -> None:
    """An existing ref's range stays counted from its remote head, release line included."""
    repo = init_git_repo(tmp_path / "repo")
    remote = git(repo, "rev-parse", "HEAD")
    release = _forge_release_line(
        repo, subjects=("fix: declare policy", "backport: release ci fix")
    )
    proposed = _commit(repo, "fix: lane work", "lane")

    report = _report(repo, proposed=proposed, remote=remote, target="refs/heads/proposal/feature")

    assert report["verdict"] == "block"
    assert f"commit_subject_invalid:{release}:backport: release ci fix" in cast(
        "list[str]", report["required_gaps"]
    )
