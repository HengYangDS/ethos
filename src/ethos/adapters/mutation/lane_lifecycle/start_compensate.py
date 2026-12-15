"""Materialize and compensate the Git effects one Work Lane start owes its repository."""

import os
import sqlite3
from typing import TYPE_CHECKING

from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.worktree_effects import remove_worktree
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.branch.roles import BranchRolePolicy
    from ethos.contracts.semantic import Attestation


def _start_effect(
    policy: BranchRolePolicy, branch: str, head: str, candidate_head: str
) -> GitEffect:
    return GitEffect(
        updates={f"refs/heads/{branch}": GitRefUpdate(expected="0" * len(head), desired=head)},
        assertions={f"refs/heads/{policy.candidate_branch}": candidate_head},
    )


def create_started_ref(
    repo: Path,
    *,
    policy: BranchRolePolicy,
    branch: str,
    head: str,
    candidate_head: str,
    holder_ref: str,
) -> Attestation:
    effect = _start_effect(policy, branch, head, candidate_head)
    plan = compile_observed_git_effect(
        repo,
        None,
        effect,
        head=current_tracked_head(repo),
        prior_attestations={},
        policy={
            "operation": "lane.start",
            "subject": branch,
            "holder_ref": holder_ref,
            "candidate_branch": policy.candidate_branch,
        },
    )
    return execute_git_effect(repo, plan, issuer=holder_ref)


def _delete_started_ref(
    repo: Path,
    *,
    policy: BranchRolePolicy,
    branch: str,
    head: str,
    candidate_head: str,
    holder_ref: str,
) -> None:
    effect = _start_effect(policy, branch, head, candidate_head).inverse()
    plan = compile_observed_git_effect(
        repo,
        None,
        effect,
        head=head,
        prior_attestations={},
        policy={
            "operation": "lane.start.compensate",
            "subject": branch,
            "holder_ref": holder_ref,
            "candidate_branch": policy.candidate_branch,
        },
    )
    execute_git_effect(repo, plan, issuer=holder_ref)


def rollback_start(
    repo: Path,
    *,
    policy: BranchRolePolicy,
    branch: str,
    target: Path,
    head: str,
    candidate_head: str,
    holder_ref: str,
    lease: dict[str, object] | None,
    ref_created: bool,
    worktree_created: bool | None,
) -> list[str]:
    """Compensate proved creations; retain unknown projections and their dependencies.

    A cleanup failure is named by its step's code alone, never by the error's own message, since
    the original failure leads the refusal. A Lease revoke whose commit cannot be confirmed is
    answered by the report's own read of the Lease after compensation, which states whether the
    row is still there.
    """
    if worktree_created is None and os.path.lexists(target):
        return ["lane_start_worktree_cleanup_failed"]
    if worktree_created:
        try:
            remove_worktree(repo, target, branch=branch, head=head, force=False)
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return ["lane_start_worktree_cleanup_failed"]
    if lease is not None:
        try:
            revoke_lease(
                state_database(repo),
                request=LeaseOperationRequest(
                    operation="revoke",
                    branch=branch,
                    holder_ref=holder_ref,
                    generation=integer_value(lease["generation"]),
                    expires_at=str(lease["expires_at"]),
                    apply=True,
                ),
            )
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return ["lane_start_lease_cleanup_failed"]
    if ref_created:
        try:
            _delete_started_ref(
                repo,
                policy=policy,
                branch=branch,
                head=head,
                candidate_head=candidate_head,
                holder_ref=holder_ref,
            )
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return ["lane_start_ref_cleanup_failed"]
    return []
