"""A current effect's own fast-forward of the accepted branch lends the accepted identity.

A release branch that stands at a commit made before the adoption, beside the accepted line,
joins that line in the effect that fast-forwards the accepted branch over it. Every other
pre-state keeps the refusal, and a recorded effect is read by the accepted head of its reading.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING
from typing import Any
from typing import NamedTuple

import pytest

from ethos.adapters.repo.git_effect_observation import observe_git_effect
from ethos.adapters.repo.git_effect_observation import resolve_git_effect_repository
from ethos.adapters.repo.profile import accepted_line
from ethos.adapters.repo.profile import repository_identities
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from tests.support.ethos_cli_runner import run_ethos
from tests.support.git_effect import plan
from tests.support.governed_repository import git
from tests.support.governed_repository import start_adopted_candidate
from tests.support.proof import seed_executed_proof

if TYPE_CHECKING:
    from pathlib import Path

REFUSAL = "repository_historical_identity_invalid:"
UNHOOKED = ("-c", "core.hooksPath=/dev/null")
ACTOR = "agent:test:case:agent-test"


class _Diverged(NamedTuple):
    repo: Path
    candidate: Path
    accepted: str
    release: str
    first: str


def _commit(repo: Path, tree_of: str, *parents: str) -> str:
    """Create a commit that holds the tree of `tree_of` over `parents`, on no ref."""
    words = [word for parent in parents for word in ("-p", parent)]
    return git(repo, "commit-tree", f"{tree_of}^{{tree}}", *words, "-m", "chore: a case commit")


def _diverged(tmp_path: Path) -> _Diverged:
    """Declare the mirror on the accepted head and put the release branch before the adoption.

    The release commit is a child of the first commit, so no commit of its history carries the
    profile, and the accepted head does not descend from it.
    """
    repo, candidate = start_adopted_candidate(tmp_path, release_mirror="accepted_ff")
    first = git(repo, "rev-list", "--max-parents=0", "dev")
    release = _commit(repo, first, first)
    git(repo, *UNHOOKED, "update-ref", "refs/heads/main", release)
    return _Diverged(repo, candidate, git(repo, "rev-parse", "dev"), release, first)


def _moved(case: _Diverged, new: str, *, alone: bool = False, release: str = "") -> GitEffect:
    """Move the release branch to `new`, with the accepted branch unless it moves alone."""
    mirror = {"refs/heads/main": GitRefUpdate(expected=release or case.release, desired=new)}
    if alone:
        return GitEffect(updates=mirror, assertions={"refs/heads/dev": case.accepted})
    accepted = {"refs/heads/dev": GitRefUpdate(expected=case.accepted, desired=new)}
    return GitEffect(updates=mirror | accepted)


def _identity(repo: Path, revision: str) -> str:
    return repository_identities(repo, (revision,))[revision]


def _closeout(case: _Diverged, *extra: str) -> dict[str, Any]:
    """Run one closeout that exits 0 and return the result as it was emitted."""
    words = ("land", "--closeout", *extra, "--expect-head", case.accepted, "--json")
    return run_ethos(*words, cwd=case.repo, full_payload=False)


def test_the_effect_s_own_fast_forward_lends_the_accepted_identity(tmp_path: Path) -> None:
    """The head that the effect gives the accepted branch descends from the pre-state."""
    case = _diverged(tmp_path)
    merged = _commit(case.repo, case.accepted, case.accepted, case.release)
    effect = _moved(case, merged)

    resolved = resolve_git_effect_repository(
        case.repo, effect, observe_git_effect(case.repo, effect)
    )

    assert accepted_line(case.repo) == ("refs/heads/dev", case.accepted)
    assert resolved == _identity(case.repo, case.accepted)


@pytest.mark.parametrize(
    "shape",
    [
        "the mirror moves alone",
        "the head does not descend from the pre-state",
        "the head leaves the accepted line",
        "the pre-state's history carried the profile",
    ],
)
def test_every_other_effect_from_the_same_state_is_refused(tmp_path: Path, shape: str) -> None:
    """Only a fast-forward of the accepted branch over a profile-less pre-state lends."""
    case = _diverged(tmp_path)
    repo, accepted, release = case.repo, case.accepted, case.release
    if shape == "the head does not descend from the pre-state":
        effect = _moved(case, _commit(repo, accepted, accepted))
    elif shape == "the head leaves the accepted line":
        effect = _moved(case, _commit(repo, accepted, release))
    elif shape == "the pre-state's history carried the profile":
        carried = _commit(repo, accepted, case.first)
        release = _commit(repo, case.first, case.first, carried)
        git(repo, *UNHOOKED, "update-ref", "refs/heads/main", release)
        effect = _moved(case, _commit(repo, accepted, accepted, release), release=release)
    else:
        effect = _moved(case, _commit(repo, accepted, accepted, release), alone=True)

    with pytest.raises(ValueError, match=REFUSAL):
        resolve_git_effect_repository(repo, effect, observe_git_effect(repo, effect))


def test_a_declared_absent_pre_state_asks_no_identity_of_the_mirror(tmp_path: Path) -> None:
    """A plan that declares the pre-state absent reads none from it, as before this rule."""
    case = _diverged(tmp_path)
    merged = _commit(case.repo, case.accepted, case.accepted, case.release)
    effect = _moved(case, merged, alone=True)

    resolved = resolve_git_effect_repository(
        case.repo, effect, observe_git_effect(case.repo, effect), allow_absent_prestate=True
    )

    assert resolved == _identity(case.repo, case.accepted)


def test_a_recorded_effect_is_read_by_the_accepted_head_of_its_reading(tmp_path: Path) -> None:
    """A recorded reading produces nothing, so the effect's own update lends nothing to it.

    The reading itself is as before this rule: refused until the accepted ref stands on the
    head that descends from the pre-state, read afterwards. In a fixture every commit carries
    one identity, so the answer does not show which head lent it.
    """
    case = _diverged(tmp_path)
    merged = _commit(case.repo, case.accepted, case.accepted, case.release)
    effect = _moved(case, merged)
    recorded = plan(case.repo, effect)

    def read() -> str:
        return resolve_git_effect_repository(
            case.repo, effect, {"head": case.accepted}, plan=recorded, historical_identity=True
        )

    with pytest.raises(ValueError, match=REFUSAL):
        read()
    for ref in ("refs/heads/dev", "refs/heads/main"):
        git(case.repo, *UNHOOKED, "update-ref", ref, merged)
    assert read() == _identity(case.repo, case.accepted)


def test_a_legacy_accepted_name_is_the_line_that_fast_forwards(tmp_path: Path) -> None:
    """The line's ref is the one that the committed table names, not only the standard name."""
    case = _diverged(tmp_path)
    repo = case.repo
    git(repo, *UNHOOKED, "branch", "-m", "dev", "trunk")
    table = repo / ".ethos/workspace.toml"
    table.write_text('[branch_roles]\naccepted_branch = "trunk"\n', encoding="utf-8")
    git(repo, *UNHOOKED, "add", ".ethos/workspace.toml")
    git(repo, *UNHOOKED, "commit", "-q", "-m", "chore: name trunk as the accepted branch")
    named = git(repo, "rev-parse", "HEAD")
    merged = _commit(repo, named, named, case.release)
    effect = GitEffect(
        updates={
            "refs/heads/trunk": GitRefUpdate(expected=named, desired=merged),
            "refs/heads/main": GitRefUpdate(expected=case.release, desired=merged),
        }
    )

    resolved = resolve_git_effect_repository(repo, effect, observe_git_effect(repo, effect))

    assert accepted_line(repo) == ("refs/heads/trunk", named)
    assert resolved == _identity(repo, named)


def test_closeout_takes_the_diverged_mirror_once_the_candidate_holds_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without the release branch's history the mirror refuses; with it the closeout lands.

    A preview observes, so the refused one exits 0 as the two passes do.
    """
    monkeypatch.setenv("ETHOS_ACTOR", ACTOR)
    case = _diverged(tmp_path)
    (case.candidate / "README.md").write_text("# Next\n", encoding="utf-8")
    git(case.candidate, "commit", "-q", "-am", "docs: change the candidate")
    ahead = git(case.candidate, "rev-parse", "HEAD")
    seed_executed_proof(case.candidate, ahead)

    refused = _closeout(case, "--candidate-head", ahead)

    assert refused["verdict"] == "block", refused
    assert "release_mirror_diverged" in json.dumps(refused)
    assert git(case.repo, "rev-parse", "main") == case.release

    subject = "chore: take the release branch's history"
    git(case.candidate, "merge", "-q", "-s", "ours", "-m", subject, case.release)
    merged = git(case.candidate, "rev-parse", "HEAD")
    seed_executed_proof(case.candidate, merged)
    preview = _closeout(case, "--candidate-head", merged)
    applied = _closeout(case, "--apply", "--authorize", "--candidate-head", merged)

    assert (preview["verdict"], preview["state"]) == ("pass", "ready_to_closeout"), preview
    assert (applied["verdict"], applied["state"]) == ("pass", "accepted_validated"), applied
    heads = {git(case.repo, "rev-parse", ref) for ref in ("dev", "main", "candidate/dev")}
    assert heads == {merged}
