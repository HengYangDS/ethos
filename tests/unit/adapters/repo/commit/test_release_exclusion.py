"""Exercise the release line that a new proposal ref excludes from its introduced range."""

import shlex
from pathlib import Path
from typing import cast

import pytest

from ethos.adapters.admission.publication import ref_update_admission_report
from ethos.adapters.repo.git_object import zero_oid
from ethos.contracts.branch.roles import load_branch_role_policy
from tests.support.ethos_cli_runner import run_ethos
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import lane_start_arguments
from tests.unit.adapters.repo.commit.support import commit_named
from tests.unit.adapters.repo.commit.support import policy_text
from tests.unit.adapters.repo.commit.support import range_report
from tests.unit.cli.land.publication.support import branch_publication_fixture

PROPOSAL = "refs/heads/proposal/feature"
RELEASE_LINE = ("fix: declare policy", "backport: release ci fix")


def _subject_gap(commit: str, subject: str) -> str:
    return f"commit_subject_invalid:{commit}:{subject}"


def _forge_release_line(
    repo: Path, *, subjects: tuple[str, ...] = RELEASE_LINE, remote_name: str = "origin"
) -> str:
    """Commit a forge-advanced release line, publish it, and carry it on dev."""
    git(repo, "checkout", "-b", "forge-line")
    for index, subject in enumerate(subjects):
        commit_named(
            repo, subject, f"release-{index}", policy=policy_text() if index == 0 else None
        )
    head = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", f"refs/remotes/{remote_name}/main", head)
    git(repo, "checkout", "dev")
    git(repo, "merge", "--ff-only", "forge-line")
    return head


def _accepted_repository(tmp_path: Path, name: str = "repo") -> tuple[Path, str]:
    repo = init_git_repo(tmp_path / name)
    baseline = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", "refs/remotes/origin/dev", baseline)
    return repo, baseline


def _creation_report(
    repo: Path, proposed: str, *, remote_name: str = "origin"
) -> dict[str, object]:
    return range_report(
        repo, proposed=proposed, remote=zero_oid(repo), target=PROPOSAL, remote_name=remote_name
    )


@pytest.mark.parametrize("remote_name", ["origin", "upstream"])
def test_new_proposal_ref_excludes_commits_published_on_the_release_branch(
    tmp_path: Path, remote_name: str
) -> None:
    """A new proposal ref is not judged on history the declared remote already publishes."""
    repo = init_git_repo(tmp_path / remote_name)
    git(repo, "update-ref", f"refs/remotes/{remote_name}/dev", git(repo, "rev-parse", "HEAD"))
    release = _forge_release_line(repo, remote_name=remote_name)
    lane = commit_named(repo, "fix: lane work", "lane")

    report = _creation_report(repo, lane, remote_name=remote_name)

    assert report["verdict"] == "pass"
    assert report["state"] == "admitted"
    assert report["baseline_source"] == "declared_remote_accepted_ref"
    assert report["release_exclusion"] == release
    assert report["revisions"] == [lane]


def test_new_non_proposal_ref_keeps_the_whole_range(tmp_path: Path) -> None:
    """The exclusion belongs to a new proposal ref; another new ref is fully enforced."""
    repo, baseline = _accepted_repository(tmp_path)
    release = _forge_release_line(repo)
    lane = commit_named(repo, "fix: lane work", "lane")

    report = range_report(
        repo,
        proposed=lane,
        remote=zero_oid(repo),
        target="refs/heads/topic",
        trusted_baseline=baseline,
    )

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [_subject_gap(release, RELEASE_LINE[1])]


def test_lane_commit_in_the_same_range_is_still_refused(tmp_path: Path) -> None:
    """The exclusion is reachability from the release branch, not a pass for the range."""
    repo, _ = _accepted_repository(tmp_path)
    _forge_release_line(repo)
    lane = commit_named(repo, "invalid lane subject", "lane")

    report = _creation_report(repo, lane)

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [_subject_gap(lane, "invalid lane subject")]


@pytest.mark.parametrize(
    "holder", ["", "refs/remotes/origin/feature", "refs/remotes/upstream/main"]
)
def test_only_the_declared_remote_release_branch_is_excluded(tmp_path: Path, holder: str) -> None:
    """Another branch of the remote, or another remote's release branch, excludes nothing."""
    repo, _ = _accepted_repository(tmp_path)
    _forge_release_line(repo, subjects=("fix: declare policy", "fix: release ci fix"))
    git(repo, "checkout", "-b", "local-line")
    local = commit_named(repo, "invalid unpublished", "local")
    git(repo, "checkout", "dev")
    if holder:
        git(repo, "update-ref", holder, local)

    report = _creation_report(repo, local)

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [_subject_gap(local, "invalid unpublished")]
    assert report["revisions"] == [local]


@pytest.mark.parametrize(
    ("merge_subject", "outcome"),
    [("fix: merge the release line", "admitted"), ("Merge branch forge-line", "refused")],
)
def test_diverged_release_line_joined_by_a_lane_merge(
    tmp_path: Path, merge_subject: str, outcome: str
) -> None:
    """Only the merge and the lane are judged when the release line diverged from accepted."""
    repo = init_git_repo(tmp_path / "repo")
    git(repo, "checkout", "-b", "forge-line")
    commit_named(repo, RELEASE_LINE[0], "release-0", policy=policy_text())
    release = commit_named(repo, RELEASE_LINE[1], "release-1")
    git(repo, "update-ref", "refs/remotes/origin/main", release)
    git(repo, "checkout", "dev")
    accepted = commit_named(repo, "fix: accepted work", "accepted", policy=policy_text())
    git(repo, "update-ref", "refs/remotes/origin/dev", accepted)
    git(repo, "merge", "--no-ff", "-m", merge_subject, "forge-line")
    merge = git(repo, "rev-parse", "HEAD")
    lane = commit_named(repo, "fix: lane work", "lane")

    report = _creation_report(repo, lane)

    assert report["revisions"] == [merge, lane]
    assert report["required_gaps"] == (
        [] if outcome == "admitted" else [_subject_gap(merge, merge_subject)]
    )


def _diverged_lane(
    tmp_path: Path, *, published: bool, lane_subject: str = "fix: lane work"
) -> tuple[Path, str, tuple[str, str, str]]:
    """Carry a release line on a lane born from accepted, then move the accepted ref on."""
    accepted_root, _, accepted = branch_publication_fixture(tmp_path, accepted=True)
    lane = Path(run_ethos(*lane_start_arguments(accepted_root), cwd=accepted_root)["data"]["path"])
    git(lane, "checkout", "-q", "-b", "forge-line")
    first = commit_fixture_file(lane, "RELEASE.md", "# release\n", "fix: release ci fix")
    release = commit_fixture_file(lane, "BACKPORT.md", "# backport\n", "backport without a type")
    git(lane, "checkout", "-q", "-")
    git(lane, "merge", "-q", "--ff-only", "forge-line")
    proposed = commit_fixture_file(lane, "FIX.md", "# fix\n", lane_subject)
    if published:
        branch = load_branch_role_policy(lane).release_branch
        git(lane, "update-ref", f"refs/remotes/origin/{branch}", release)
    git(lane, "checkout", "-q", "--detach", f"{accepted}~1")
    later = commit_fixture_file(lane, "LATER.md", "# later\n", "fix: later accepted line")
    git(lane, "checkout", "-q", "-")
    git(lane, "update-ref", "refs/remotes/origin/dev", later)
    return lane, accepted, (first, release, proposed)


@pytest.mark.parametrize("state", ["published", "unpublished"])
def test_lane_birth_baseline_takes_the_same_exclusion(tmp_path: Path, state: str) -> None:
    """A diverged proposal counted from its accepted lane birth still excludes the release line."""
    lane, accepted, (first, release, proposed) = _diverged_lane(
        tmp_path, published=state == "published"
    )

    report = _creation_report(lane, proposed)

    assert report["baseline_source"] == "native_lane_birth_accepted_provenance"
    assert report["baseline_commit"] == accepted
    if state == "published":
        assert report["verdict"] == "pass"
        assert report["release_exclusion"] == release
        assert report["revisions"] == [proposed]
    else:
        assert report["verdict"] == "block"
        assert report["release_exclusion"] == ""
        assert report["revisions"] == [first, release, proposed]
        assert cast("list[str]", report["required_gaps"])[0].startswith(
            f"commit_subject_invalid:{release}:"
        )


def test_refused_proposal_diagnostic_lists_only_introduced_commits(tmp_path: Path) -> None:
    """A refused proposal's read-only log leaves out the release line it did not judge."""
    lane, accepted, (_, release, proposed) = _diverged_lane(
        tmp_path, published=True, lane_subject="lane without a type"
    )

    report = ref_update_admission_report(
        lane,
        target_ref=PROPOSAL,
        proposed_head=proposed,
        remote_head=zero_oid(lane),
        remote_name="origin",
    )

    commits = cast("dict[str, object]", report["commit_policy_admission"])
    assert commits["release_exclusion"] == release
    assert commits["revisions"] == [proposed]
    assert report["boundary"] == "introduced_commits"
    assert shlex.split(str(report["next_action"]))[-4:] == [
        "log",
        "--format=fuller",
        f"{accepted}..{proposed}",
        f"^{release}",
    ]


@pytest.mark.parametrize("case", ["absent", "unreadable"])
def test_absent_or_unreadable_release_branch_enforces_the_whole_range(
    tmp_path: Path, case: str
) -> None:
    repo, _ = _accepted_repository(tmp_path)
    release = _forge_release_line(repo)
    lane = commit_named(repo, "fix: lane work", "lane")
    if case == "absent":
        git(repo, "update-ref", "-d", "refs/remotes/origin/main")
    else:
        git(repo, "update-ref", "refs/remotes/origin/main", git(repo, "rev-parse", "HEAD^{tree}"))

    report = _creation_report(repo, lane)

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [_subject_gap(release, RELEASE_LINE[1])]
    assert report["release_exclusion"] == ""


def test_existing_proposal_ref_keeps_the_accepted_range(tmp_path: Path) -> None:
    """An existing ref's range stays counted from its remote head, release line included."""
    repo = init_git_repo(tmp_path / "repo")
    remote = git(repo, "rev-parse", "HEAD")
    release = _forge_release_line(repo)
    proposed = commit_named(repo, "fix: lane work", "lane")

    report = range_report(repo, proposed=proposed, remote=remote, target=PROPOSAL)

    assert report["verdict"] == "block"
    assert report["release_exclusion"] == ""
    assert report["required_gaps"] == [_subject_gap(release, RELEASE_LINE[1])]
