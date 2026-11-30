"""A lane takes history that a declared peer's accepted branch already holds."""

from __future__ import annotations

from typing import TYPE_CHECKING
from typing import Any

import pytest

from ethos.adapters.repo.commit.integration import commit_range_admission_report
from ethos.adapters.repo.commit.integration import peer_accepted_history
from tests.support.ethos_cli_runner import run_ethos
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


def _merge(work: Path, source: str, *, named: bool = True) -> dict[str, Any]:
    """Start from the source, resolve the one conflict and continue."""
    started = apply_merge(work, preview_merge(work, "start", source))
    assert started["data"]["state"] == "merge_pending", started
    (work / "README.md").write_text("# Lane and peer contribution\n")
    git(work, "add", "README.md")
    return apply_merge(work, preview_merge(work, "continue", source if named else None))


def _refused_start(work: Path, source: str) -> list[str]:
    """Return the gaps of a start that the command blocks, after asserting that no ref moved."""
    command = ("lane", "refresh-base", "--strategy", "merge", "--mode", "start")
    refs = git(work, "for-each-ref", "--format=%(refname) %(objectname)")
    report = run_ethos(*command, "--source-ref", source, "--json", cwd=work)
    assert report["verdict"] == "block", report
    assert git(work, "for-each-ref", "--format=%(refname) %(objectname)") == refs
    return list(report["required_gaps"])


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


@pytest.mark.parametrize("unreadable", [False, True])
def test_declaration_that_does_not_read_whole_admits_no_peer_ref(tmp_path, unreadable):
    """A declaration with a gap, or one that does not parse, admits no peer ref and no history."""
    work = native_merge_fixture(tmp_path, pending=False)
    unsigned = _unsigned_successor(work)[1]
    git(work, "update-ref", PEER, unsigned)
    _configure(work, "gitlab")
    assert peer_accepted_history(work) == (unsigned,)
    release = work / ".ethos" / "release.toml"
    role = 'role = "public_distribution"'
    assert role in release.read_text()
    gapped = release.read_text().replace(role, 'role = "not an identifier"')
    release.write_text("not toml [" if unreadable else gapped)
    assert _refused_start(work, PEER) == ["merge_source_ref_invalid"]
    assert peer_accepted_history(work) == ()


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
    with pytest.raises(AssertionError, match=f"commit_signature_missing:{unsigned}"):
        _merge(work, LANE)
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
