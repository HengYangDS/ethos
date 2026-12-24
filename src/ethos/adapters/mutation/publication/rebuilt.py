"""Order a rebuilt history for its peers and read what each of them still lacks.

A peer that lacks any of it must otherwise be empty. Until a new project claims the address of the
renamed old one, both forges redirect that address to the old project, which holds the originals.
"""

from typing import TYPE_CHECKING

from ethos.adapters.mutation.publication.observation import observe_remote_namespaces
from ethos.adapters.repo.commit.rebuild.readiness import record_path
from ethos.adapters.repo.commit.repaired import applied_rebuild
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import zero_oid
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.outcome import require

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

# Each ref with the values its peer may hold: the one it has here, and the one a rebuild gave it.
type Step = dict[str, tuple[str, str]]
_ORDER = ("for-each-ref", "--sort=creatordate", "--format=%(refname)", "refs/tags/")


def rebuilt_steps(root: Path, record: str) -> list[Step]:
    """Return each publication in order: every tag alone, the oldest first, then the branches.

    A tag's push then carries about one release, for a forge that limits the size of a push.
    """
    rebuilt = applied_rebuild(root, record_path(root, record))
    policy = load_branch_role_policy(root)
    tags = run_git(root, *_ORDER).stdout.split()
    branches = [f"refs/heads/{name}" for name in (policy.accepted_branch, policy.release_branch)]
    given = {ref: rebuilt.refs.get(ref, (old, old))[1] for ref, old in rebuilt.olds.items()}
    zero = zero_oid(root)
    values: dict[str, tuple[str, str]] = {}
    for ref in dict.fromkeys((*tags, *branches, *given)):
        # A retired ref was removed by the apply; it is not published and not here to read.
        if ref in given and given[ref] != zero:
            here = ref_head(root, ref)
            require(here, "rebuild_ref_state")
            values[ref] = (here, given[ref])
    alone = [{ref: values[ref]} for ref in tags if ref in values]
    return [*alone, {ref: values[ref] for ref in branches if ref in values}]


def unpublished(
    root: Path, remotes: Mapping[str, str], steps: list[Step]
) -> tuple[dict[str, set[str]], list[str]]:
    """Return the refs that each peer lacks, and the peers that hold anything else."""
    values = {ref: held for step in steps for ref, held in step.items()}
    missing: dict[str, set[str]] = {}
    gaps: list[str] = []
    for peer, remote in remotes.items():
        listing = observe_remote_namespaces(root, remote, ("refs/heads/*", "refs/tags/*"))
        if listing.failure is not None:
            gaps.append(f"rebuild_peer_unread:{peer}")
            continue
        held = {ref: oid for ref, oid in listing.refs.items() if not ref.endswith("^{}")}
        missing[peer] = {ref for ref, (here, _given) in values.items() if held.get(ref) != here}
        if missing[peer] and any(oid not in values.get(ref, ()) for ref, oid in held.items()):
            gaps.append(f"rebuild_peer_not_empty:{peer}")
    return missing, gaps
