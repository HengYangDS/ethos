"""A lane takes history that a declared peer's accepted branch already holds."""

from __future__ import annotations

from functools import partial
from typing import TYPE_CHECKING
from typing import Any

import pytest

from ethos.adapters.gates.commit_ranges import commit_ranges_report
from ethos.adapters.repo.commit.integration import commit_range_admission_report
from ethos.adapters.repo.commit.integration import peer_accepted_history
from ethos.adapters.repo.commit.path_state import committed_path_state
from ethos.repository.release.publication import publication_topology
from tests.support.ethos_cli_runner import run_ethos
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import git
from tests.support.openspec_lifecycle import apply_merge
from tests.support.openspec_lifecycle import native_merge_fixture
from tests.support.openspec_lifecycle import preview_merge

if TYPE_CHECKING:
    from pathlib import Path

PEER = "refs/remotes/gitlab/dev"
LANE = "refs/heads/work/peer"


def _unsigned_successor(work: Path) -> tuple[str, str]:
    """Return the candidate's signed commit and an unsigned child, as a forge's web merge leaves."""
    signed = git(work, "rev-parse", "candidate/dev")
    tree = git(work, "rev-parse", f"{signed}^{{tree}}")
    unsigned = git(work, "commit-tree", tree, "-p", signed, "-m", "ci: merged on the forge")
    assert git(work, "log", "-1", "--format=%G?", unsigned) == "N"
    return signed, unsigned


def _configure(work: Path, *remotes: str) -> None:
    """Configure the named Git remotes, as a checkout that publishes to them does."""
    for remote in remotes:
        git(work, "remote", "add", remote, str(work.parent / f"{remote}.git"))


def _other_refs(work: Path) -> list[str]:
    """Return every branch and tracking ref but the checked-out Lane's, each with its value."""
    lane = git(work, "symbolic-ref", "HEAD")
    form = "--format=%(refname) %(objectname)"
    listed = git(work, "for-each-ref", form, "refs/heads", "refs/remotes", "refs/tags")
    return [line for line in listed.splitlines() if not line.startswith(f"{lane} ")]


def _start(work: Path, source: str) -> None:
    """Start from the source and resolve the one conflict."""
    started = apply_merge(work, preview_merge(work, "start", source))
    assert started["data"]["state"] == "merge_pending", started
    (work / "README.md").write_text("# Lane and peer contribution\n")
    git(work, "add", "README.md")


def _merge(work: Path, source: str, *, named: bool = True) -> dict[str, Any]:
    """Start from the source, resolve the one conflict and continue."""
    _start(work, source)
    return apply_merge(work, preview_merge(work, "continue", source if named else None))


def _state(work: Path) -> list[str]:
    """Return every ref with its value, and the status of the index and the worktree."""
    return [git(work, "for-each-ref", "--format=%(refname) %(objectname)"), git(work, "status")]


def _refused_start(work: Path, source: str) -> list[str]:
    """Return the gaps of a start that the preview and the apply both block, with no effect."""
    command = ("lane", "refresh-base", "--strategy", "merge", "--mode", "start", "--source-ref")
    exact = ("--expect-head", git(work, "rev-parse", "HEAD"), "--expect-state", "0" * 64)
    before = _state(work)
    preview = run_ethos(*command, source, "--json", cwd=work)
    applied = run_ethos_blocked(
        *command, source, *exact, "--apply", "--authorize", "--json", cwd=work
    )
    assert [preview["verdict"], applied["verdict"]] == ["block", "block"], (preview, applied)
    assert _state(work) == before
    assert preview["required_gaps"] == applied["required_gaps"], (preview, applied)
    return list(preview["required_gaps"])


@pytest.mark.parametrize("named", [True, False])
def test_lane_merges_history_that_a_declared_peer_accepted(tmp_path, named):
    """The peer's accepted branch is a merge source, and its unsigned commit is not introduced."""
    work = native_merge_fixture(tmp_path, pending=False)
    ours = git(work, "rev-parse", "HEAD")
    _signed, unsigned = _unsigned_successor(work)
    git(work, "update-ref", PEER, unsigned)
    _configure(work, "gitlab")
    others = _other_refs(work)
    kept = {"refs/heads/dev", "refs/heads/candidate/dev", PEER}
    assert kept <= {ref.split()[0] for ref in others}
    result = _merge(work, PEER, named=named)
    assert result["data"]["state"] == "base_merged", result
    assert git(work, "rev-list", "--parents", "-n", "1", "HEAD").split()[1:] == [ours, unsigned]
    assert git(work, "log", "-1", "--format=%G?", "HEAD") == "G"
    assert _other_refs(work) == others


@pytest.mark.parametrize(
    ("source", "configured"),
    [
        ("refs/remotes/elsewhere/dev", ("gitlab", "elsewhere")),
        ("refs/remotes/gitlab/main", ("gitlab",)),
        ("refs/remotes/gitlab/work/x", ("gitlab",)),
        (PEER, ()),
    ],
)
def test_merge_source_is_only_a_configured_peers_accepted_branch(tmp_path, source, configured):
    """An undeclared remote, a peer's other branches and an unconfigured peer stay refused."""
    work = native_merge_fixture(tmp_path, pending=False)
    git(work, "update-ref", source, _unsigned_successor(work)[1])
    _configure(work, *configured)
    assert _refused_start(work, source) == ["merge_source_ref_invalid"]


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('role = "public_distribution"', 'role = "not an identifier"'),
        ('ci_surface = ".gitlab-ci.yml"', 'ci_surface = "ci.yml"'),
        ('ci_surface = ".gitlab-ci.yml"', 'ci_surface = "a\\u0000b"'),
        ("[", "not toml ["),
    ],
)
def test_declaration_with_a_gap_in_its_commit_admits_no_peer_ref(tmp_path, old, new):
    """The declaration and the file that it names are judged in the commit, not in the worktree."""
    work = native_merge_fixture(tmp_path, pending=False)
    unsigned = _unsigned_successor(work)[1]
    git(work, "update-ref", PEER, unsigned)
    _configure(work, "gitlab")
    before = git(work, "rev-parse", "HEAD")
    release, surface = work / ".ethos" / "release.toml", work / ".gitlab-ci.yml"
    assert old in release.read_text()
    release.write_text(release.read_text().replace(old, new))
    surface.rename(work / "ci.yml")
    assert peer_accepted_history(work, before) == (unsigned,)
    (work / "ci.yml").rename(surface)
    head = commit_fixture(work, "chore: break the declaration")
    (work / "ci.yml").write_text("only the worktree holds this file\n")
    assert _refused_start(work, PEER) == ["merge_source_ref_invalid"]
    assert peer_accepted_history(work, head) == ()


def test_declaration_that_is_not_text_admits_no_peer_ref(tmp_path):
    """A committed declaration that does not decode names no peer and raises nothing."""
    work = native_merge_fixture(tmp_path, pending=False)
    unsigned = _unsigned_successor(work)[1]
    git(work, "update-ref", PEER, unsigned)
    _configure(work, "gitlab")
    assert peer_accepted_history(work, git(work, "rev-parse", "HEAD")) == (unsigned,)
    release = work / ".ethos" / "release.toml"
    release.write_bytes(b"\xff" + release.read_bytes())
    assert peer_accepted_history(work, commit_fixture(work, "chore: break the declaration")) == ()


def test_declared_file_is_judged_alike_in_a_commit_and_in_the_worktree(tmp_path):
    """A declared path reads alike in a commit and in the worktree, but for a link and a NUL."""
    work = native_merge_fixture(tmp_path, pending=False)
    (work / "dir").mkdir()
    for name in ("dir/in.yml", ":colon.yml", "sp ace.yml"):
        (work / name).write_text("x\n")
    (work / "link").symlink_to(".gitlab-ci.yml")
    in_commit = partial(committed_path_state, work, commit_fixture(work, "test: add paths"))

    def gaps(value: str, **judge: Any) -> list[str]:
        peer = {"provider": "gitlab", "role": "public_distribution", "ci_surface": value}
        peer["capabilities"] = ["repository", "ci_cd", "publication"]
        return publication_topology(work, {"publication": {"peers": [peer]}}, **judge)[
            "required_gaps"
        ]

    regular = [".gitlab-ci.yml", "./.gitlab-ci.yml", "dir/../.gitlab-ci.yml", "dir/in.yml"]
    refused = ["dir", "dir/", ".", "no.yml", "../x", "/x", ".."]
    values = [*regular, ":colon.yml", "sp ace.yml", *refused]
    assert [gaps(value, path_state=in_commit) for value in values] == [gaps(v) for v in values]
    assert [gaps(value) for value in (*regular, ":colon.yml", "sp ace.yml", "link")] == [[]] * 7
    nul = ("a\0b", "a\0b/../.gitlab-ci.yml")
    assert [in_commit("link"), *map(in_commit, nul)] == ["not_regular", "missing", "missing"]
    assert all(gaps(value, path_state=in_commit) for value in ("link", *nul))
    blob = git(work, "rev-parse", "HEAD:.gitlab-ci.yml")
    git(work, "update-index", "--add", "--cacheinfo", f"100644,{blob},\udcff.yml")
    at_listed = partial(committed_path_state, work, git(work, "write-tree"))
    paths = (".", "dir/..", ".gitlab-ci.yml", "dir", "no.yml")
    assert [*map(at_listed, paths)] == ["not_regular", "not_regular", "", "not_regular", "missing"]


@pytest.mark.parametrize(
    ("held_by_peer", "configured"), [(False, True), (True, True), (True, False)]
)
def test_unsigned_commit_is_admitted_only_when_a_peer_accepted_it(
    tmp_path, held_by_peer, configured
):
    """An unsigned commit from a Work Lane is refused unless a configured peer's branch holds it."""
    work = native_merge_fixture(tmp_path, pending=False)
    ours = git(work, "rev-parse", "HEAD")
    signed, unsigned = _unsigned_successor(work)
    git(work, "update-ref", LANE, unsigned)
    git(work, "update-ref", PEER, unsigned if held_by_peer else signed)
    _configure(work, *(("gitlab",) if configured else ()))
    if held_by_peer and configured:
        assert _merge(work, LANE)["data"]["state"] == "base_merged"
        return
    _start(work, LANE)
    with pytest.raises(AssertionError, match=f"commit_signature_missing:{unsigned}"):
        apply_merge(work, preview_merge(work, "continue", LANE))
    assert git(work, "rev-parse", "HEAD") == ours


def test_history_one_peer_accepted_is_still_introduced_to_another(tmp_path):
    """A proposal that holds one peer's accepted history passes for that peer only."""
    work = native_merge_fixture(tmp_path, pending=False)
    signed, unsigned = _unsigned_successor(work)
    git(work, "update-ref", PEER, unsigned)
    git(work, "update-ref", "refs/remotes/github/dev", signed)
    _configure(work, "gitlab", "github")
    _merge(work, PEER)
    head = git(work, "rev-parse", "HEAD")
    verdicts = {
        remote: commit_range_admission_report(
            work,
            target_ref="refs/heads/proposal/peer-history",
            proposed_head=head,
            remote_head="0" * len(head),
            remote_name=remote,
        )
        for remote in ("gitlab", "github")
    }
    assert verdicts["gitlab"]["verdict"] == "pass", verdicts["gitlab"]
    assert verdicts["github"]["required_gaps"] == [f"commit_signature_missing:{unsigned}"]


def test_peer_source_follows_the_rules_of_every_merge_source(tmp_path):
    """A peer's branch that the checkout never observed is missing; one that moved is refused."""
    work = native_merge_fixture(tmp_path, pending=False)
    signed, unsigned = _unsigned_successor(work)
    _configure(work, "gitlab")
    assert _refused_start(work, PEER) == ["merge_source_ref_missing"]
    git(work, "update-ref", PEER, unsigned)
    _start(work, PEER)
    tree = git(work, "rev-parse", f"{signed}^{{tree}}")
    git(work, "update-ref", PEER, git(work, "commit-tree", tree, "-p", signed, "-m", "ci: again"))
    command = ("lane", "refresh-base", "--strategy", "merge", "--mode", "continue")
    report = run_ethos(*command, "--source-ref", PEER, "--json", cwd=work)
    assert report["required_gaps"] == ["merge_source_ref_changed"], report


def test_history_cannot_declare_the_peer_that_exempts_it(tmp_path):
    """The Lane's head declares the peers; a peer that the merged history adds exempts nothing."""
    work = native_merge_fixture(tmp_path, pending=False)
    ours = git(work, "rev-parse", "HEAD")
    scratch = tmp_path / "fork"
    git(work, "worktree", "add", "--detach", str(scratch), "candidate/dev")
    release = scratch / ".ethos" / "release.toml"
    declared = 'git_remote = "github"'
    assert declared in release.read_text()
    release.write_text(release.read_text().replace(declared, 'git_remote = "fork"'))
    unsigned = commit_fixture(scratch, "ci: publish to the fork", signed=False)
    assert git(work, "log", "-1", "--format=%G?", unsigned) == "N"
    git(work, "worktree", "remove", str(scratch))
    git(work, "update-ref", LANE, unsigned)
    git(work, "update-ref", "refs/remotes/fork/dev", unsigned)
    _configure(work, "fork")
    _start(work, LANE)
    with pytest.raises(AssertionError, match=f"commit_signature_missing:{unsigned}"):
        apply_merge(work, preview_merge(work, "continue", LANE))
    assert git(work, "rev-parse", "HEAD") == ours


def test_proof_gate_still_judges_that_history_for_the_peers_release_branch(tmp_path):
    """After the merge, the range of the same peer's release branch still holds the commit."""
    work = native_merge_fixture(tmp_path, pending=False)
    signed, unsigned = _unsigned_successor(work)
    git(work, "update-ref", PEER, unsigned)
    git(work, "update-ref", "refs/remotes/gitlab/main", signed)
    _configure(work, "gitlab")
    _merge(work, PEER)
    report = commit_ranges_report(work, current_head=git(work, "rev-parse", "HEAD"))
    assert [target["verdict"] for target in report["targets"]] == ["pass", "block"], report
    assert report["required_gaps"] == [f"commit_signature_missing:{unsigned}"]
