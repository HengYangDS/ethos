"""Bounded retirement of one absorbed, unbound Work Lane ref."""

from functools import partial
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.actor import process_actor
from ethos.adapters.admission.ref_intent import committed_ref_intent
from ethos.adapters.admission.ref_move_policy import prepared_deletion_gaps
from ethos.adapters.mutation.decision import admission_decision
from ethos.adapters.mutation.decision import mutation_envelope
from ethos.adapters.mutation.lane_retirement.absorbed_continuation import continuation
from ethos.adapters.mutation.lane_retirement.absorbed_continuation import require_recovery_plan
from ethos.adapters.mutation.lane_retirement.absorbed_lease import absorbed_lease
from ethos.adapters.mutation.lane_retirement.absorbed_lease import lease_drift_gap
from ethos.adapters.mutation.lane_retirement.absorbed_lease import revoke_expired_lease
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.commit.conservation import accepted_contribution
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.git_effects import admit_git_effect
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.status.workspace import workspace_status
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.admission import DecisionBasis
from ethos.contracts.admission import MutationSubject
from ethos.contracts.branch.roles import ROLE_ACCEPTED_ROOT
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from ethos.contracts.verdict import reduce_verdicts
from ethos.contracts.verdict import report_verdict
from ethos.contracts.verdict import unconfirmed_gap

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from ethos.contracts.plan import TransitionPlan
    from ethos.contracts.verdict import Verdict


def retire_absorbed_ref(
    *,
    root: Path,
    branch: str,
    expect_head: str,
    accepted_head: str,
    authorize: bool,
    confirm_irreversible: bool,
    apply: bool,
) -> dict[str, object]:
    """Retire one exact unbound ref whose contribution is verifiably accepted."""
    repo = repository_root(root)
    policy = load_branch_role_policy(repo)
    status = workspace_status(repo)
    branch = branch.strip()
    expect_head = expect_head.strip()
    accepted_head = accepted_head.strip()
    current_ref = ref_head(repo, branch, expected="0" * 40) if branch else ""
    current_accepted = ref_head(repo, policy.accepted_branch, expected="0" * 40)
    lease, lease_state, lease_gap = absorbed_lease(repo, branch)
    worktrees = cast("list[dict[str, object]]", status["worktrees"])
    linked = any(str(item.get("branch") or "") == branch for item in worktrees)
    desired = "0" * len(expect_head)
    recovery_intent = (
        committed_ref_intent(
            root=repo,
            operation="lane.retire",
            desired=desired,
            ref_name=f"refs/heads/{branch}",
        )
        if branch and expect_head
        else {}
    )
    recovering = (
        current_ref == desired
        and bool(recovery_intent.get("present"))
        and not recovery_intent.get("gap")
        and recovery_intent.get("old_value") == expect_head
    )
    contribution = (
        accepted_contribution(repo, expect_head, accepted_head)
        if expect_head and accepted_head
        else {}
    )
    gaps = [
        gap
        for failed, gap in (
            (
                status.get("role") != ROLE_ACCEPTED_ROOT,
                "absorbed_ref_requires_accepted_root",
            ),
            (not policy.is_topic_branch(branch), "absorbed_ref_role_invalid"),
            (not branch, "branch_required"),
            (not expect_head, "expect_head_required"),
            (not accepted_head, "accepted_head_required"),
            (current_ref == desired and not recovering, "absorbed_ref_missing"),
            (
                expect_head and current_ref not in {expect_head, desired},
                "absorbed_ref_head_mismatch",
            ),
            (
                accepted_head and current_accepted != accepted_head,
                "accepted_head_mismatch",
            ),
            (linked, "absorbed_ref_worktree_linked"),
            (bool(lease_gap), lease_gap),
            (apply and not authorize, "authorization_required"),
            (apply and not confirm_irreversible, "irreversible_confirmation_required"),
        )
        if failed
    ]
    if not gaps and current_ref == expect_head:
        # The prepared hook refuses these deletions; the preview names its gap instead of an apply.
        gaps.extend(prepared_deletion_gaps(repo, f"refs/heads/{branch}", expect_head))
    contribution_verdict = report_verdict(contribution)
    verdict = reduce_verdicts("block" if gaps else "pass", contribution_verdict)
    if expect_head and accepted_head and contribution_verdict != "pass":
        gaps.append(
            "absorbed_ref_conservation_unknown"
            if contribution_verdict == "unknown"
            else "absorbed_ref_not_accepted"
        )
    required_gaps = list(dict.fromkeys(gaps))
    effect = (
        GitEffect(
            updates={
                f"refs/heads/{branch}": GitRefUpdate(
                    expected=expect_head,
                    desired=desired,
                )
            },
            assertions={f"refs/heads/{policy.accepted_branch}": accepted_head},
        )
        if verdict == "pass"
        else None
    )
    mutation = _mutation(
        repo=repo,
        branch=branch,
        expect_head=expect_head,
        accepted_head=accepted_head,
        authorize=authorize,
        confirm_irreversible=confirm_irreversible,
        apply=apply,
        verdict=verdict,
        required_gaps=required_gaps,
    )
    report: dict[str, object] = {
        "verdict": verdict,
        "state": (
            "blocked"
            if verdict != "pass"
            else "ready_to_retire_absorbed_ref"
            if not apply
            else "planned"
        ),
        "branch": branch,
        "head": expect_head,
        "accepted_head": accepted_head,
        "contribution": contribution,
        "mutation": mutation,
        "required_gaps": required_gaps,
    }
    report |= continuation(
        repo,
        branch=branch,
        expect_head=expect_head,
        accepted_head=accepted_head,
        authorize=authorize,
        confirm_irreversible=confirm_irreversible,
        apply=apply,
        required_gaps=required_gaps,
    )

    block_transition = partial(
        _block_transition,
        repo=repo,
        branch=branch,
        expect_head=expect_head,
        accepted_head=accepted_head,
        authorize=authorize,
        confirm_irreversible=confirm_irreversible,
        apply=apply,
    )

    if verdict != "pass" or effect is None:
        return report
    try:
        plan = _admitted_retirement_plan(
            repo,
            effect,
            branch=branch,
            expect_head=expect_head,
            accepted_branch=policy.accepted_branch,
            accepted_head=accepted_head,
            recovering=recovering,
            recovery_intent=recovery_intent,
        )
    except (OSError, ValueError) as error:
        return block_transition(report, [str(error)], error=error)
    transition = {
        "state": "git_effect_admitted",
        "effect": plan.effect,
        "plan_digest": plan.digest,
    }
    admitted_report = report | {"transition": transition}
    if not apply:
        return admitted_report
    drift = (
        _effect_drift_gaps(
            repo,
            branch=branch,
            expect_head=expect_head,
            accepted_branch=policy.accepted_branch,
            accepted_head=accepted_head,
            lease_state=lease_state,
            lease=lease,
        )
        if not recovering
        else []
    )
    if drift:
        return block_transition(admitted_report, drift)
    try:
        attestation = execute_git_effect(
            repo,
            plan,
            issuer=process_actor(),
        )
    except (OSError, ValueError) as error:
        return block_transition(admitted_report, [str(error)], error=error)
    revoked = admitted_report | {
        "transition": transition | {"attestation": attestation.model_dump(mode="json")}
    }
    blocked = _revoke_after_effect(
        revoked,
        repo=repo,
        branch=branch,
        lease_state=lease_state,
        lease=lease,
        block=block_transition,
    )
    return (
        blocked
        if blocked is not None
        else _project_retirement_postcondition(
            revoked,
            _retirement_observation(repo, branch, expect_head, accepted_head),
        )
    )


def _revoke_after_effect(
    revoked: dict[str, object],
    *,
    repo: Path,
    branch: str,
    lease_state: str,
    lease: dict[str, object],
    block: Callable[..., dict[str, object]],
) -> dict[str, object] | None:
    """Revoke an expired row after the ref deletion; a failure blocks with its gaps and cause."""
    if lease_state != "expired":
        return None
    gaps, failure = revoke_expired_lease(repo, branch, lease)
    return block(revoked, gaps, error=failure) if gaps else None


def _block_transition(
    current: dict[str, object],
    gaps: list[str],
    *,
    repo: Path,
    branch: str,
    expect_head: str,
    accepted_head: str,
    authorize: bool,
    confirm_irreversible: bool,
    apply: bool,
    error: Exception | None = None,
) -> dict[str, object]:
    """Report a blocked transition: its gaps, the mutation, its evidence and the next step."""
    unknown = gaps == ["absorbed_ref_conservation_unknown"] or any(
        unconfirmed_gap(gap) for gap in gaps
    )
    verdict = "unknown" if unknown else "block"
    return (
        current
        | {
            "verdict": verdict,
            # A commit nobody can confirm is not a refusal the store made.
            "state": "unknown" if verdict == "unknown" else "blocked",
            "required_gaps": gaps,
            "mutation": _mutation(
                repo=repo,
                branch=branch,
                expect_head=expect_head,
                accepted_head=accepted_head,
                authorize=authorize,
                confirm_irreversible=confirm_irreversible,
                apply=apply,
                verdict=verdict,
                required_gaps=gaps,
            ),
            **({"failure": error.evidence()} if isinstance(error, ProcessExecutionError) else {}),
        }
        | continuation(
            repo,
            branch=branch,
            expect_head=expect_head,
            accepted_head=accepted_head,
            authorize=authorize,
            confirm_irreversible=confirm_irreversible,
            apply=apply,
            required_gaps=gaps,
        )
    )


def _admitted_retirement_plan(
    repo: Path,
    effect: GitEffect,
    *,
    branch: str,
    expect_head: str,
    accepted_branch: str,
    accepted_head: str,
    recovering: bool,
    recovery_intent: dict[str, object],
) -> TransitionPlan:
    policy = {
        "operation": "lane.retire",
        "retirement_kind": "absorbed-ref",
        "branch": branch,
        "accepted_branch": accepted_branch,
        "accepted_head": accepted_head,
        "holder_ref": process_actor(),
        "repository_prestate": "absent",
    }
    values = {
        "absorbed_ref": branch,
        "absorbed_head": expect_head,
        "accepted_head": accepted_head,
        "lease_state": "missing",
    }
    plan = compile_observed_git_effect(
        repo,
        None,
        effect,
        head=current_tracked_head(repo),
        prior_attestations={},
        policy=policy,
        values=values,
    )
    if recovering and plan.digest != recovery_intent.get("plan_digest"):
        plan = compile_observed_git_effect(
            repo,
            None,
            effect,
            head=current_tracked_head(repo),
            prior_attestations={},
            policy=policy | {"holder_ref": ""},
            values=values,
        )
        require_recovery_plan(plan.digest, recovery_intent)
    admit_git_effect(repo, plan)
    return plan


def _project_retirement_postcondition(
    report: dict[str, object], observed: dict[str, object]
) -> dict[str, object]:
    """Return the exact postcondition projection without mutating prior state."""
    if any(
        observed[key] != expected
        for key, expected in (
            ("ref_state", "absent"),
            ("worktree_binding", "absent"),
            ("lease_state", "missing"),
        )
    ):
        return report | {
            "verdict": "block",
            "state": "blocked",
            "required_gaps": ["absorbed_ref_postcondition_failed"],
            "next_action": "ethos lane status --json",
        }
    return report | {
        "state": "retired_absorbed_ref",
        "retired": observed,
        "next_action": "ethos status --json",
        "user_decision_required": False,
    }


def _mutation(
    *,
    repo: Path,
    branch: str,
    expect_head: str,
    accepted_head: str,
    authorize: bool,
    confirm_irreversible: bool,
    apply: bool,
    verdict: Verdict,
    required_gaps: list[str],
) -> dict[str, object]:
    expected_state = {
        "root": repo.as_posix(),
        "branch": branch,
        "expect_head": expect_head,
        "accepted_head": accepted_head,
        "authorize": authorize,
        "confirm_irreversible": confirm_irreversible,
    }
    decision = admission_decision(
        subject=MutationSubject(
            action="lane.retire.absorbed-ref",
            resource=f"refs/heads/{branch}",
            expected_state=expected_state,
        ),
        verdict=verdict,
        basis=DecisionBasis(
            enforcement_boundary="git_ref_compare_and_swap",
            identity_basis="accepted_head_ancestor_and_absent_or_expired_lease",
            state_bindings=tuple(expected_state),
            evidence_boundary="current_unbound_ref_observation",
            verifier_provenance="current_runner",
            time_basis="evaluation_time",
        ),
        policy_ref="commitment:lane-retire-absorbed-ref",
        required_gaps=tuple(str(item) for item in required_gaps),
        why=("exact_absorbed_ancestor_ready",) if verdict == "pass" else (),
    )
    return mutation_envelope(
        command="lane-retire-absorbed-ref",
        apply=apply,
        authorized=authorize and confirm_irreversible,
        expect_head=expect_head,
        decision=decision,
    )


def _retirement_observation(
    repo: Path,
    branch: str,
    head: str,
    accepted_head: str,
) -> dict[str, object]:
    status = workspace_status(repo)
    worktrees = cast("list[dict[str, object]]", status["worktrees"])
    return {
        "branch": branch,
        "head": head,
        "accepted_head": accepted_head,
        "ref_state": "absent" if not ref_head(repo, branch) else "present",
        "worktree_binding": (
            "linked"
            if any(str(item.get("branch") or "") == branch for item in worktrees)
            else "absent"
        ),
        "lease_state": observe_lease(state_database(repo), branch).state,
    }


def _effect_drift_gaps(
    repo: Path,
    *,
    branch: str,
    expect_head: str,
    accepted_branch: str,
    accepted_head: str,
    lease_state: str,
    lease: dict[str, object],
) -> list[str]:
    """Re-observe every destructive precondition immediately before the ref CAS."""
    status = workspace_status(repo)
    worktrees = cast("list[dict[str, object]]", status["worktrees"])
    conservation_verdict = report_verdict(accepted_contribution(repo, expect_head, accepted_head))
    lease_gap = lease_drift_gap(repo, branch, lease_state, lease)
    return [
        gap
        for failed, gap in (
            (
                status.get("role") != ROLE_ACCEPTED_ROOT,
                "absorbed_ref_requires_accepted_root",
            ),
            (ref_head(repo, branch) != expect_head, "absorbed_ref_head_drift"),
            (ref_head(repo, accepted_branch) != accepted_head, "accepted_head_drift"),
            (
                any(str(item.get("branch") or "") == branch for item in worktrees),
                "absorbed_ref_worktree_appeared",
            ),
            (bool(lease_gap), lease_gap),
            (
                conservation_verdict != "pass",
                "absorbed_ref_conservation_unknown"
                if conservation_verdict == "unknown"
                else "absorbed_ref_conservation_drift",
            ),
        )
        if failed
    ]
