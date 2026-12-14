"""Admit a push of issue data, the refs where the issue carrier keeps issues and their authors.

A creation or a fast-forward to a declared peer passes when every commit it adds has the tree the
carrier writes and holds no protected peer identity; a deletion or a rewrite is refused. The commit
rules of branches (message, signature, baseline) do not apply: the carrier writes unsigned commits
with no message and no baseline by design. Both push entries call this first and return its report
for an issue-data ref, so they give one verdict.
"""

from typing import TYPE_CHECKING

from ethos.adapters.admission.peer_identity_push import peer_identity_push_gaps
from ethos.adapters.repo.git import git_stdout
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git import run_git
from ethos.contracts.branch.roles import ISSUE_DATA_MANDATORY
from ethos.contracts.branch.roles import ISSUE_DATA_REF
from ethos.contracts.branch.roles import ISSUE_DATA_TREES
from ethos.contracts.branch.roles import ROLE_ISSUE_DATA
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.normalization.coercion import string_sequence
from ethos.repository.release.configuration import release_config
from ethos.repository.release.publication import publication_topology
from ethos.repository.release.publication import topology_remotes

if TYPE_CHECKING:
    import re
    from pathlib import Path

_ZERO = frozenset({"0" * 40, "0" * 64})
# What the identity read answers when the trusted commit's profile cannot be read.
_MODE_UNREAD = "peer_identity_mode_unread"


def issue_data_admission(
    repo: Path,
    target_ref: str,
    pushed_head: str,
    remote_head: str,
    remote_name: str,
) -> dict[str, object] | None:
    """Return the push report of an issue-data ref, or None for any other ref."""
    if not ISSUE_DATA_REF.fullmatch(target_ref):
        return None
    accepted = load_branch_role_policy(repo).accepted_branch
    policy_ref = git_stdout(repo, "rev-parse", "--verify", "--quiet", f"refs/heads/{accepted}")
    gaps = _refusals(repo, target_ref, pushed_head, remote_head, remote_name)
    advisories: list[str] = []
    if not gaps and not policy_ref:
        gaps = [f"issue_data_policy_unread:{target_ref}"]
    if not gaps:
        # No remote-tracking ref exists for these namespaces, so only the peer's own advertisement
        # says what it holds; a tracking read would rescan the history the peer already has.
        gaps, advisories = peer_identity_push_gaps(
            repo,
            remote=remote_name,
            pushed=pushed_head,
            trusted=policy_ref,
            advertisement="network",
        )
        if _MODE_UNREAD in advisories:
            # The branch resolved but its profile cannot answer, which is the same unread policy
            # as an absent branch: an advisory alone would let the push through.
            gaps = [f"issue_data_policy_unread:{target_ref}"]
            advisories = [item for item in advisories if item != _MODE_UNREAD]
    return {
        "verdict": "block" if gaps else "pass",
        "state": "blocked" if gaps else "admitted",
        "decision": {
            "action": "block" if gaps else "allow",
            "reason": "issue_data_not_admitted" if gaps else "push_admitted",
        },
        "pushed_head": pushed_head,
        "target_ref": target_ref,
        "ref_kind": ROLE_ISSUE_DATA,
        "role": ROLE_ISSUE_DATA,
        "policy_ref": policy_ref,
        "proposed_head": pushed_head,
        "proposed_commit": "" if pushed_head in _ZERO else pushed_head,
        "remote_head": remote_head,
        "remote_name": remote_name,
        "peer_identity_advisories": advisories,
        "required_gaps": gaps,
        "satisfies_repository_proof": False,
        "mints_authority": False,
        "next_action": "",
    }


def _refusals(
    repo: Path, target_ref: str, pushed: str, remote_head: str, remote_name: str
) -> list[str]:
    """Return the first refusal class that applies: deletion, peer, rewrite, then shape."""
    if pushed in _ZERO:
        return [f"issue_data_deletion_refused:{target_ref}"]
    topology = publication_topology(repo, release_config(repo))
    peers = list(string_sequence(topology.get("required_gaps")))
    if not peers and remote_name not in topology_remotes(topology).values():
        peers = [
            f"publication_remote_target_unknown:{remote_name}"
            if remote_name
            else "publication_remote_name_missing"
        ]
    if peers:
        return peers
    current = "" if remote_head in _ZERO else remote_head
    if current and not is_ancestor(repo, current, pushed):
        return [f"issue_data_rewrite_refused:{target_ref}"]
    namespace = next(k for k in ISSUE_DATA_TREES if target_ref.startswith(k))
    pattern, subtree = ISSUE_DATA_TREES[namespace]
    named, matching = ISSUE_DATA_MANDATORY[namespace]
    if run_git(repo, "cat-file", "-t", pushed, check=False).stdout.strip() != "commit":
        return [f"issue_data_shape_refused:{target_ref}:{pushed}"]
    listed = run_git(repo, "rev-list", pushed, *([f"^{current}"] if current else ())).stdout
    return [
        f"issue_data_shape_refused:{target_ref}:{commit}"
        for commit in listed.split()
        if not _carrier_shaped(
            repo, f"{commit}^{{tree}}", pattern, subtree, named=named, matching=matching
        )
    ]


def _carrier_shaped(
    repo: Path,
    tree: str,
    pattern: re.Pattern[str],
    subtree: str,
    *,
    named: str,
    matching: re.Pattern[str] | None,
) -> bool:
    """Whether a commit's tree is exactly what the carrier writes for its namespace."""
    entries = _entries(repo, tree)
    if entries is None:
        return False
    for mode, kind, oid, name in entries:
        if kind == "tree" and subtree and name == subtree:
            inner = _entries(repo, oid)
            if inner is None or any(row[:2] != ("100644", "blob") for row in inner):
                return False
        elif (mode, kind) != ("100644", "blob") or not pattern.fullmatch(name):
            return False
    names = {name for _mode, _kind, _oid, name in entries}
    return named in names and (matching is None or any(matching.fullmatch(n) for n in names))


def _entries(repo: Path, tree: str) -> list[tuple[str, str, str, str]] | None:
    """Read one tree's entries as (mode, kind, object, name); None when it cannot be read."""
    listed = run_git(repo, "ls-tree", "-z", tree, check=False)
    if listed.returncode:
        return None
    rows = []
    for record in filter(None, listed.stdout.split("\0")):
        metadata, name = record.split("\t", 1)
        mode, kind, oid = metadata.split()
        rows.append((mode, kind, oid, name))
    return rows
