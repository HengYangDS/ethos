"""Both push entries admit carrier-shaped issue data to a declared peer and refuse the rest."""

from typing import TYPE_CHECKING

import pytest

from ethos.adapters.admission.publication import push_admission_report
from ethos.adapters.admission.publication import ref_update_admission_report
from ethos.adapters.process import run_command
from ethos.normalization.coercion import string_sequence
from tests.support.fixture_signer import GIT_SECONDS
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import write_publication_topology
from tests.support.governed_repository import write_test_profile
from tests.support.runtime_scenarios import install_fixture_hook_runtime

if TYPE_CHECKING:
    from pathlib import Path

BUG = f"refs/bugs/{'a' * 64}"
AUTHOR = f"refs/identities/{'b' * 64}"
ZERO = "0" * 40
# A reserved name the owner opts in as private, so the fixture names no private-class literal.
HOST = "forge.example.invalid"
Tree = dict[str, "str | Tree"]


def _git(repo: Path, stdin: str, *args: str) -> str:
    completed = run_command(repo, ("git", *args), stdin=stdin, check=True, timeout=GIT_SECONDS)
    return completed.stdout.strip()


def _tree(repo: Path, entries: Tree) -> str:
    rows = [
        f"100644 blob {_git(repo, value, 'hash-object', '-w', '--stdin')}\t{name}"
        if isinstance(value, str)
        else f"040000 tree {_tree(repo, value)}\t{name}"
        for name, value in entries.items()
    ]
    return _git(repo, "".join(f"{row}\n" for row in rows), "mktree")


def _carrier(repo: Path, entries: Tree, *parents: str) -> str:
    """Write one commit as the carrier does: the given tree, no message, no signature."""
    links = [arg for parent in parents for arg in ("-p", parent)]
    return _git(repo, "", "commit-tree", "--no-gpg-sign", _tree(repo, entries), *links)


def _bug(repo: Path, clock: int, *parents: str, **extra: Tree) -> str:
    entries: Tree = {"ops": f'{{"clock": {clock}}}', f"version-{clock}": "", **extra}
    return _carrier(repo, {**entries, f"edit-clock-{clock}": str(clock)}, *parents)


def _both(repo: Path, ref: str, pushed: str, peer_head: str = ZERO, remote: str = "gitlab"):
    """Return the push entry's report after checking the ref-update entry agrees with it."""
    pushed_report = push_admission_report(
        root=repo, target_ref=ref, pushed_head=pushed, remote_head=peer_head, remote_name=remote
    )
    updated = ref_update_admission_report(
        repo, target_ref=ref, proposed_head=pushed, remote_head=peer_head, remote_name=remote
    )
    passed = pushed_report["verdict"] == "pass"
    # Both entries build their report from the issue-data dict, so only `state` can differ; the
    # rest are asserted as literals here, which is what a divergence would have to break.
    assert (updated["verdict"], updated["required_gaps"]) == (
        pushed_report["verdict"],
        pushed_report["required_gaps"],
    )
    assert updated["state"] == ("observed" if passed else "blocked")
    assert (pushed_report["ref_kind"], pushed_report["role"]) == ("issue_data", "issue_data")
    accepted = run_command(
        repo,
        ("git", "rev-parse", "--verify", "--quiet", "refs/heads/dev"),
        check=False,
        timeout=GIT_SECONDS,
    ).stdout.strip()
    assert pushed_report["policy_ref"] == accepted
    assert pushed_report["decision"] == (
        {"action": "allow", "reason": "push_admitted"}
        if passed
        else {"action": "block", "reason": "issue_data_not_admitted"}
    )
    assert pushed_report["state"] == ("admitted" if passed else "blocked")
    return pushed_report


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """Provide a repository whose declared peer `gitlab` is a local bare remote holding dev."""
    repo = init_git_repo(tmp_path / "repo")
    write_publication_topology(repo)
    peer = tmp_path / "peer.git"
    git(tmp_path, "init", "--bare", "-q", str(peer))
    git(repo, "remote", "add", "gitlab", str(peer))
    git(repo, "remote", "add", "github", str(tmp_path / "github.git"))
    git(repo, "config", "remote.gitlab.forgePrivate", "true")
    git(repo, "config", "--add", "remote.gitlab.forgeFormer", f"host={HOST}")
    write_test_profile(repo, peer_identity={"mode": "required"})
    commit_fixture(repo, "declare the required peer identity mode")
    git(repo, "push", "-q", "--no-verify", "gitlab", "HEAD:refs/heads/dev")
    return repo


def test_carrier_data_passes_by_creation_and_fast_forward(repo: Path) -> None:
    """A carrier-shaped issue and author pass with the issue-data kind and the keys callers read."""
    first = _bug(repo, 1, **{"create-clock-1": "1", "extra": {"file0": "attached"}})
    second = _bug(repo, 2, first)
    author = _carrier(repo, {"version": "{}"})

    for ref, pushed, peer_head in (
        (BUG, first, ZERO),
        (BUG, second, first),
        (AUTHOR, author, ZERO),
    ):
        report = _both(repo, ref, pushed, peer_head)
        assert report["verdict"] == "pass", report["required_gaps"]
        assert (report["ref_kind"], report["role"], report["hook"]) == (
            "issue_data",
            "issue_data",
            "pre-push",
        )
        assert report["decision"] == {"action": "allow", "reason": "push_admitted"}
        assert report["policy_ref"] == git(repo, "rev-parse", "dev")
        assert (report["proposed_commit"], report["next_action"]) == (pushed, "")


@pytest.mark.parametrize(
    ("ref", "entries"),
    [
        (BUG, {"ops": "{}", "README.md": "other content"}),
        (BUG, {"ops": "{}", "docs": {"page": "other content"}}),
        (BUG, {"ops": "{}", "extra": {"nested": {"file0": "x"}}}),
        (BUG, {"version-1": "{}"}),
        (BUG, {"edit-clock-1": "1"}),
        (BUG, {"ops": "{}", "create-clock-1": "1"}),
        (AUTHOR, {"version": "{}", "ops": "{}"}),
        (AUTHOR, {}),
    ],
    ids=[
        "stray-blob",
        "other-tree",
        "extra-holds-a-tree",
        "only-version",
        "no-ops",
        "no-version",
        "author-with-ops",
        "empty-tree",
    ],
)
def test_a_commit_outside_the_carriers_shape_is_refused(
    repo: Path, ref: str, entries: Tree
) -> None:
    """Only the carrier's blobs and its one blob tree pass; the gap names the ref and commit."""
    pushed = _carrier(repo, entries)
    report = _both(repo, ref, pushed)
    assert report["required_gaps"] == [f"issue_data_shape_refused:{ref}:{pushed}"]
    assert report["decision"] == {"action": "block", "reason": "issue_data_not_admitted"}


def test_a_merge_of_two_carrier_commits_passes(repo: Path) -> None:
    """git-bug merges concurrent edits into a commit with two parents; its tree is the shape too."""
    left, right = _bug(repo, 1), _bug(repo, 2)
    merged = _carrier(repo, {"ops": "{}", "version-3": "", "edit-clock-3": "3"}, left, right)
    assert _both(repo, BUG, merged, left)["verdict"] == "pass"


def test_a_clone_without_its_accepted_branch_refuses_issue_data(repo: Path) -> None:
    """The mode is read at the accepted branch; without one the push is refused, never passed."""
    pushed = _bug(repo, 1)
    git(repo, "checkout", "--detach")
    git(repo, "branch", "-D", "dev")
    assert _both(repo, BUG, pushed)["required_gaps"] == [f"issue_data_policy_unread:{BUG}"]


def test_only_the_commits_a_push_adds_are_judged(repo: Path) -> None:
    """A commit the peer's current value covers is not read; the shape walk starts after it."""
    held = _carrier(repo, {"ops": "{}", "README.md": "already on the peer"})
    assert _both(repo, BUG, _bug(repo, 2, held), held)["verdict"] == "pass"


def test_a_deletion_a_rewrite_and_an_undeclared_peer_are_refused(repo: Path) -> None:
    """Each refusal names its own cause before any commit is read."""
    first, other = _bug(repo, 1), _bug(repo, 7)
    cases = (
        (ZERO, first, "gitlab", f"issue_data_deletion_refused:{BUG}"),
        (other, first, "gitlab", f"issue_data_rewrite_refused:{BUG}"),
        (first, ZERO, "elsewhere", "publication_remote_target_unknown:elsewhere"),
    )
    for pushed, peer_head, remote, gap in cases:
        assert _both(repo, BUG, pushed, peer_head, remote)["required_gaps"] == [gap]


@pytest.mark.parametrize("ref", ["refs/bugs/x", "refs/bugsy/x", "refs/notes/commits"])
def test_a_malformed_issue_ref_stays_unknown(repo: Path, ref: str) -> None:
    """A name outside the namespaces' exact form takes the ordinary refusal in both entries."""
    pushed = _bug(repo, 1)
    report = push_admission_report(
        root=repo, target_ref=ref, pushed_head=pushed, remote_head=ZERO, remote_name="gitlab"
    )
    updated = ref_update_admission_report(
        repo, target_ref=ref, proposed_head=pushed, remote_head=ZERO, remote_name="gitlab"
    )
    baseline = f"commit_range_trusted_baseline_required:{ref}"
    for entry, gaps in (
        (report, [f"publication_ref_unavailable:unknown:other:{ref}", baseline]),
        (updated, [baseline]),
    ):
        assert (entry["verdict"], entry["ref_kind"], entry["role"]) == ("block", "unknown", "other")
        assert string_sequence(entry["required_gaps"]) == gaps


def test_issue_data_that_names_a_protected_peer_is_refused_until_advertised(repo: Path) -> None:
    """The mode is read at the accepted branch; a fed host in `ops` refuses until advertised."""
    pushed = _carrier(repo, {"ops": f'{{"message": "ssh git@{HOST}"}}', "version-1": ""})
    report = _both(repo, BUG, pushed)
    assert report["required_gaps"] == ["peer_identity_literal:host:1:1:1"]
    git(repo, "update-ref", BUG, pushed)
    git(repo, "push", "-q", "--no-verify", "gitlab", f"{BUG}:{BUG}")
    assert _both(repo, BUG, pushed, pushed)["verdict"] == "pass"
    # The publication request path asks for a tracking read; for these namespaces only the peer's
    # own advertisement says what it holds, so the same push passes through that caller too.
    tracking = push_admission_report(
        root=repo,
        target_ref=BUG,
        pushed_head=pushed,
        remote_head=pushed,
        remote_name="gitlab",
        advertisement="tracking",
    )
    assert tracking["verdict"] == "pass", tracking["required_gaps"]


def test_an_unreadable_profile_at_the_accepted_branch_refuses_issue_data(repo: Path) -> None:
    """A branch whose profile cannot answer is the same unread policy as an absent branch."""
    (repo / ".ethos/profile.toml").write_text("profile_id = 1\n", encoding="utf-8")
    commit_fixture(repo, "break the profile at the accepted branch")
    git(repo, "push", "-q", "--no-verify", "gitlab", "HEAD:refs/heads/dev")
    pushed = _bug(repo, 1)
    assert _both(repo, BUG, pushed)["required_gaps"] == [f"issue_data_policy_unread:{BUG}"]


def _push(repo: Path, *refspecs: str) -> int:
    """Push as Git does, through the hook launchers ETHOS installs for this repository."""
    command = ("git", "push", "-q", "gitlab", *refspecs)
    return run_command(repo, command, check=False, timeout=GIT_SECONDS).returncode


def test_carrier_data_crosses_the_pre_push_hook_and_history_stays(repo: Path) -> None:
    """Both namespaces arrive through the hook; a forced rewrite and a deletion are refused."""
    install_fixture_hook_runtime(repo)
    issue, author = _bug(repo, 1), _carrier(repo, {"version": "{}"})
    assert _push(repo, f"{issue}:{BUG}", f"{author}:{AUTHOR}") == 0
    peer = repo.parent / "peer.git"
    assert git(peer, "rev-parse", BUG, AUTHOR).split() == [issue, author]

    assert _push(repo, f"+{_bug(repo, 9)}:{BUG}") != 0
    assert _push(repo, f":{BUG}") != 0
    assert git(peer, "rev-parse", BUG) == issue
