"""Materialize and compensate the Git effects one Work Lane start owes its repository."""

import os
import sqlite3
from typing import TYPE_CHECKING

from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.worktree_effects import remove_worktree
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.codes.gaps import names_registered_code
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import outcome_of
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from ethos.contracts.verdict import unconfirmed_gap
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from collections.abc import Callable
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


def _revoke_lease(repo: Path, branch: str, holder_ref: str, lease: dict[str, object]) -> None:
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


def _cleanup_step(code: str, step: Callable[[], object]) -> list[str]:
    """Run one compensation step and name its failure, or return no gap.

    An unconfirmed write keeps its own code, so the report takes `unknown` rather than naming a
    failure the store never made. Every other failure is named by the step's code alone, never by
    its prose: the original failure leads the refusal, and these gaps only say which step failed.
    A `RuntimeError` or `ValueError` whose message is not a registered code is a defect, and it is
    re-raised.
    """
    try:
        step()
    except CommitUncertainError as error:
        return [str(error)]
    except OutcomeError as error:
        unknown = [gap for gap in outcome_of(error).gaps if unconfirmed_gap(gap)]
        return unknown or [code]
    except (OSError, sqlite3.Error) as error:
        gaps = [gap for gap in refused_gaps(error) if unconfirmed_gap(gap)]
        return gaps or [code]
    except (RuntimeError, ValueError) as error:
        if not names_registered_code(str(error)):
            raise
        return [code]
    return []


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

    A step that fails stops the rollback and names itself: a retained worktree keeps the Lease
    and the ref that name it. The report's own read of the Lease states whether the row is
    still there after a revoke, so an unconfirmed commit is reported rather than assumed gone.
    """
    if worktree_created is None and os.path.lexists(target):
        return ["lane_start_worktree_cleanup_failed"]
    if worktree_created:
        gaps = _cleanup_step(
            "lane_start_worktree_cleanup_failed",
            lambda: remove_worktree(repo, target, branch=branch, head=head, force=False),
        )
        if gaps:
            return gaps
    if lease is not None:
        gaps = _cleanup_step(
            "lane_start_lease_cleanup_failed",
            lambda: _revoke_lease(repo, branch, holder_ref, lease),
        )
        if gaps:
            return gaps
    if ref_created:
        gaps = _cleanup_step(
            "lane_start_ref_cleanup_failed",
            lambda: _delete_started_ref(
                repo,
                policy=policy,
                branch=branch,
                head=head,
                candidate_head=candidate_head,
                holder_ref=holder_ref,
            ),
        )
        if gaps:
            return gaps
    return []
