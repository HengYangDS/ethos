"""A `.git` entry is reviewed content unless Git ignores it or it names this repository."""

from typing import cast

import pytest

import ethos.adapters.mutation.lane_retirement.content as content
from ethos.contracts.outcome import OutcomeError
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import git
from tests.support.lane_scenarios import derive_abandonment


def test_a_gitfile_below_an_ignored_path_naming_this_repository_refuses(divergent_lane):
    """An exempted `.git` file that keeps its administration here is a live worktree of ours."""
    repo, lane = divergent_lane
    (lane / ".gitignore").write_text("build/\n", encoding="utf-8")
    git(lane, "add", ".gitignore")
    commit_fixture(lane, "ignore build")
    admin = repo / ".git" / "worktrees" / "scratch"
    admin.mkdir(parents=True)
    (lane / "build/scratch").mkdir(parents=True)
    (lane / "build/scratch/.git").write_text(f"gitdir: {admin}\n", encoding="utf-8")
    (lane / "build/scratch/scratch.txt").write_text("scratch\n", encoding="utf-8")

    with pytest.raises(OutcomeError) as caught:
        _ = content.reviewed_content(lane)

    assert "retirement_nested_repository" in str(caught.value)


def test_a_foreign_gitfile_below_an_ignored_path_is_reviewed_content(
    divergent_lane, tmp_path, monkeypatch
):
    """A gitfile naming another repository is deleted with its ignored directory.

    The walk hands the check a path relative to the lane, not to the process working directory,
    so this case reads the snapshot from the accepted root: a relative read would miss the file
    and refuse it as foreign to nothing.
    """
    repo, lane = divergent_lane
    (lane / ".gitignore").write_text("build/\n", encoding="utf-8")
    git(lane, "add", ".gitignore")
    commit_fixture(lane, "ignore build")
    foreign = tmp_path / "foreign"
    (foreign / ".git").mkdir(parents=True)
    (lane / "build/scratch").mkdir(parents=True)
    (lane / "build/scratch/.git").write_text(f"gitdir: {foreign / '.git'}\n", encoding="utf-8")
    (lane / "build/scratch/scratch.txt").write_text("scratch\n", encoding="utf-8")
    monkeypatch.chdir(repo)

    snapshot = content.reviewed_content(lane)

    assert "build/scratch/.git" in cast("dict[str, object]", snapshot["entries"])


def test_a_git_below_an_ignored_path_is_reviewed_content(divergent_lane):
    """A scratch repository is deleted with its ignored directory; the review list already shows it.

    Measured on 2026-12-14 at `6903eb095`: a pytest `--basetemp` repository under `build/`, which
    Git ignores and the review lists as `build/`, refused the snapshot as a nested repository.
    """
    repo, lane = divergent_lane
    (lane / ".gitignore").write_text("build/\n", encoding="utf-8")
    git(lane, "add", ".gitignore")
    commit_fixture(lane, "ignore build")
    (lane / "build/scratch/.git").mkdir(parents=True)
    (lane / "build/scratch/scratch.txt").write_text("scratch\n", encoding="utf-8")

    snapshot = content.reviewed_content(lane)

    assert "build/scratch/.git" in cast("dict[str, object]", snapshot["entries"])
    result = derive_abandonment(repo, review_content=True)
    assert result["verdict"] == "pass", result


def test_a_git_outside_ignored_paths_refuses_the_review(divergent_lane):
    """A repository the lane's Git view does not ignore may hold foreign history; keep it."""
    _repo, lane = divergent_lane
    (lane / "nested/.git").mkdir(parents=True)
    (lane / "nested/scratch.txt").write_text("scratch\n", encoding="utf-8")

    with pytest.raises(OutcomeError) as caught:
        _ = content.reviewed_content(lane)

    assert "retirement_nested_repository" in str(caught.value)
