"""Read-only authority and live-state admission for exact Git effects."""

from collections.abc import Mapping
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.actor import process_actor
from ethos.adapters.admission.ref_move_policy import resolve_ref_move_policy
from ethos.adapters.holder_identity import holder_gaps
from ethos.adapters.mutation.proof_admission import proof_attestation
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effect_observation import observe_git_effect
from ethos.adapters.repo.git_effect_observation import resolve_git_effect_repository
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.branch.roles import ROLE_WORK_LANE
from ethos.contracts.outcome import refusal
from ethos.contracts.outcome import require
from ethos.contracts.plan import git_effect_from_plan
from ethos.contracts.proof.plan import proof_acceptance_purpose
from ethos.contracts.semantic import Attestation
from ethos.contracts.value import mutable_json

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.plan import GitEffect
    from ethos.contracts.plan import TransitionPlan


def require_effect_permission(effect: GitEffect, plan: TransitionPlan) -> None:
    """Admit one CAS only through exact operation-bound authority."""
    if _is_exact_effect_authority(effect, plan):
        return
    message = "git_effect_permission_denied"
    raise ValueError(message)


def admit_git_effect_state(
    root: Path,
    plan: TransitionPlan,
    effect: GitEffect,
    *,
    environment: Mapping[str, str] | None,
    detached_branch: str,
) -> tuple[dict[str, object], bool, str]:
    """Return one fully admitted current observation shared by preview, apply and recovery."""
    observed = observe_git_effect(root, effect, environment=environment)
    refs = cast("dict[str, str]", observed["refs"])
    expected = {name: update.expected for name, update in effect.updates.items()}
    desired = {name: update.desired for name, update in effect.updates.items()}
    recovering = refs == desired
    if observed["assertions"] != effect.assertions:
        message = "git_effect_cas_mismatch"
        raise ValueError(message)
    if recovering:
        require_lease_generation(root, plan, detached_branch=detached_branch)
        repository = (
            resolve_git_effect_repository(
                root, effect, observed, environment=environment, plan=plan
            )
            if "repository_identity_transitions" in plan.policy
            else ""
        )
        require_effect_proof(root, plan)
        return observed, True, repository
    require_plan_prestate(root, plan, effect, detached_branch=detached_branch)
    repository = resolve_git_effect_repository(
        root,
        effect,
        observed,
        environment=environment,
        plan=plan,
        allow_absent_prestate=plan.policy.get("repository_prestate") == "absent",
    )
    if refs != expected:
        message = "git_effect_cas_mismatch"
        raise ValueError(message)
    require_effect_proof(root, plan)
    return observed, False, repository


def require_effect_proof(root: Path, plan: TransitionPlan) -> None:
    """Keep fresh transition authorization separate from immutable result validation."""
    purpose = proof_acceptance_purpose(plan.policy)
    if (
        "repository_identity_transitions" not in plan.policy
        and purpose == "repository"
        and plan.policy.get("transition") != "candidate.integrate"
    ):
        return
    proof = Attestation.model_validate(mutable_json(plan.prior_attestations.get("proof")))
    head = proof.subject.removeprefix("git:commit:")
    if not head or proof.subject != f"git:commit:{head}":
        message = "repository_identity_transition_proof_invalid"
        raise ValueError(message)
    if purpose == "local-source":
        effect = git_effect_from_plan(plan)
        target, update = next(iter(effect.updates.items()))
        policy = resolve_ref_move_policy(root, target, update.expected, update.desired)
        branch_refs = tuple(effect.assertions)
        ref = f"refs/heads/{policy.candidate_branch}"
        branch = branch_refs[0].removeprefix("refs/heads/") if len(branch_refs) == 1 else ""
        if (
            plan.policy.get("transition") != "candidate.integrate"
            or set(effect.updates) != {ref}
            or policy.role_for_branch(branch) != ROLE_WORK_LANE
            or effect
            != policy.candidate_effect(
                branch=branch,
                current_head=head,
                candidate_head=effect.updates[ref].expected,
            )
        ):
            message = "local_source_acceptance_effect_forbidden"
            raise ValueError(message)
    admitted, gaps = proof_attestation(
        root,
        head,
        repository_transition=True,
        store=local_state_root(root),
        attestation_id=proof.id,
        acceptance_purpose=purpose,
    )
    if gaps:
        raise refusal(*gaps)
    if admitted is None or admitted.canonical_json() != proof.canonical_json():
        message = "repository_identity_transition_proof_invalid"
        raise ValueError(message)


def _is_exact_effect_authority(effect: GitEffect, plan: TransitionPlan) -> bool:
    """Admit the primitive only when policy binds this exact effect digest."""
    return (
        plan.policy.get("operation") == "git.ref.compare-and-swap"
        and plan.policy.get("effect_digest") == effect.digest()
    )


def require_plan_prestate(
    root: Path,
    plan: TransitionPlan,
    effect: GitEffect,
    *,
    detached_branch: str = "",
) -> None:
    """Reject a carried plan whose exact mutation facts have gone stale."""
    values = plan.facts.get("values")
    facts = values if isinstance(values, Mapping) else {}
    expected_refs = {ref: update.expected for ref, update in effect.updates.items()}
    if facts.get("refs") != expected_refs or facts.get("assertions") != effect.assertions:
        message = "git_effect_plan_prestate_mismatch"
        raise ValueError(message)
    require_lease_generation(
        root,
        plan,
        detached_branch=detached_branch,
    )
    head = str(plan.facts.get("head") or "")
    current = current_tracked_head(root)
    operation = str(plan.policy.get("transition") or plan.policy.get("operation") or "")
    if operation == "lane.start.compensate":
        if head not in {update.expected for update in effect.updates.values()}:
            message = "git_effect_plan_prestate_stale"
            raise ValueError(message)
    elif current != head:
        message = "git_effect_plan_prestate_stale"
        raise ValueError(message)
    if current_tree(root, head) != str(plan.facts.get("tree") or ""):
        message = "git_effect_plan_prestate_stale"
        raise ValueError(message)


def require_lease_generation(
    root: Path,
    plan: TransitionPlan,
    *,
    detached_branch: str = "",
) -> None:
    """Admit the exact Lease generation and execution identity bound by a plan."""
    values = plan.facts.get("values")
    facts = values if isinstance(values, Mapping) else {}
    generation = facts.get("lease_generation")
    if not isinstance(generation, Mapping):
        return
    branch = str(generation.get("lane_ref") or "")
    current = leases_by_branch(root).get(branch, {})
    live = lease_generation(current)
    operation = str(plan.policy.get("transition") or plan.policy.get("operation") or "")
    expected_state = str(facts.get("lease_generation_state") or "valid")
    if expected_state not in {"valid", "expired"}:
        message = "git_effect_lease_state_invalid"
        raise ValueError(message)
    if current.get("lease_state") != expected_state or mutable_json(generation) != mutable_json(
        live
    ):
        message = "git_effect_lease_generation_stale"
        raise ValueError(message)
    _require_lease_actor(plan, generation, lease=current, operation=operation, state=expected_state)
    _require_lease_execution_branch(
        root,
        plan,
        branch=branch,
        operation=operation,
        detached_branch=detached_branch,
    )


def _require_lease_actor(
    plan: TransitionPlan,
    generation: Mapping[str, object],
    *,
    lease: Mapping[str, object],
    operation: str,
    state: str,
) -> None:
    """Admit the holder, or exact deletion of the expired coordination target."""
    if state == "expired":
        effect = git_effect_from_plan(plan)
        update = effect.updates.get(f"refs/heads/{generation.get('lane_ref')}")
        actor = process_actor()
        if not (
            operation == "lane.retire"
            and plan.policy.get("retirement_kind") == "linked-lane"
            and (
                plan.policy.get("retirement_mode") in {"landed", "abandon"}
                or (
                    plan.policy.get("retirement_mode") == "superseded"
                    and plan.facts.get("values", {}).get("retained_history")
                )
            )
            and len(effect.updates) == 1
            and update is not None
            and update.expected != "0" * len(update.expected)
            and update.desired == "0" * len(update.expected)
            and actor
            and actor == plan.authority.get("actor")
        ):
            message = "git_effect_expired_lease_not_admitted"
            raise ValueError(message)
        if identity_gaps := holder_gaps(lease):
            # An expired Lease stays its own holder's to retire: the deletion of its
            # coordination ref is admitted only for the holder the store records, never for a
            # caller whose label matches a plan it compiled itself.
            raise refusal(*identity_gaps)
    elif operation.startswith("lane.start"):
        declared = str(plan.policy.get("holder_ref") or "")
        require(
            declared == str(generation.get("holder_ref") or ""),
            f"lease_holder_mismatch:{generation.get('lane_ref') or ''}",
        )
    elif identity_gaps := holder_gaps(lease):
        raise refusal(*identity_gaps)


def _require_lease_execution_branch(
    root: Path,
    plan: TransitionPlan,
    *,
    branch: str,
    operation: str,
    detached_branch: str,
) -> None:
    """Require the checkout identity independently bound by the effect plan."""
    if operation == "lane.start":
        if run_git(root, "branch", "--show-current").stdout.strip():
            message = "git_effect_lease_branch_mismatch"
            raise ValueError(message)
    elif operation != "lane.start.compensate":
        execution_branch = str(plan.policy.get("execution_branch") or branch)
        attached_branch = run_git(root, "branch", "--show-current").stdout.strip()
        if attached_branch != execution_branch and not (
            detached_branch == execution_branch
            and not attached_branch
            and current_tracked_head(root) == str(plan.facts.get("head") or "")
        ):
            message = "git_effect_lease_branch_mismatch"
            raise ValueError(message)
