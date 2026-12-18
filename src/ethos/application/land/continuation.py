"""The command one closeout reader runs next, computed from the root that must run it.

A continuation names a command the next invocation accepts. When the refusal names an accepted
root, that root's own coordinates supply the heads; a lane's head never stands in for them.
"""

import shlex
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import ethos.adapters.repo.git as git_adapter
from ethos.adapters.repo.status.bindings import accepted_worktree_root
from ethos.adapters.repo.status.workspace import integration_coordinates
from ethos.adapters.repo.status.workspace import worktree_records
from ethos.contracts.branch.roles import ROLE_ACCEPTED_ROOT
from ethos.contracts.branch.roles import BranchRolePolicy
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.normalization.coercion import string_mapping

if TYPE_CHECKING:
    from collections.abc import Mapping


def accepted_root_heads(accepted_root: Path, policy: BranchRolePolicy) -> tuple[str, str] | None:
    """Read one accepted root's own accepted and candidate heads, or None when unreadable."""
    try:
        coordinates = integration_coordinates(accepted_root, policy=policy)
    except OSError, ValueError, git_adapter.GitExecutionError, subprocess.CalledProcessError:
        return None
    listed = coordinates.get("worktrees")
    accepted_head = next(
        (
            str(entry.get("head") or "")
            for entry in (listed if isinstance(listed, list) else ())
            if isinstance(entry, dict) and entry.get("role") == ROLE_ACCEPTED_ROOT
        ),
        "",
    )
    candidate_head = str(string_mapping(coordinates.get("candidate")).get("head") or "")
    if not accepted_head or not candidate_head:
        return None
    return accepted_head, candidate_head


def accepted_closeout_command(repo: Path) -> str:
    """Name the closeout preview at the accepted root an `accepted_root_required` refusal names.

    The closeout runs at that root, so the preview carries that root's own accepted and candidate
    heads; a lane's head never stands in for them. When those coordinates cannot be read, the
    continuation is the status read of the same root.
    """
    policy = load_branch_role_policy(repo)
    worktrees = worktree_records(repo, current_path=repo, policy=policy)
    accepted_root = accepted_worktree_root(worktrees, repo).resolve()
    heads = accepted_root_heads(accepted_root, load_branch_role_policy(accepted_root))
    if heads is None:
        return shlex.join(("ethos", "status", "--root", accepted_root.as_posix(), "--json"))
    accepted_head, candidate_head = heads
    return shlex.join(
        (
            *("ethos", "land", "--closeout", "--expect-head", accepted_head),
            *("--candidate-head", candidate_head, "--root", accepted_root.as_posix(), "--json"),
        )
    )


def closeout_continuation(
    binding: Mapping[str, object], *, root: Path, accepted_head: str, candidate_head: str
) -> str:
    """Name publication, or the bootstrap verb when the advance staled an armed hook runtime.

    Only a self-hosted root builds its hook runtime from its own accepted head, so a stale
    runtime built from the replaced head needs the advanced environment before reinstalling.
    """
    location = root.resolve().as_posix()
    if not binding.get("current") and binding.get("source_commit") == accepted_head:
        return shlex.join(("mise", "--cd", location, "run", "bootstrap"))
    return shlex.join(
        ("ethos", "publish", "--expect-head", candidate_head, "--root", location, "--json")
    )
