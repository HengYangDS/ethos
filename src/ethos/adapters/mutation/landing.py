"""Git effects for Work Lane landing and accepted-root closeout."""

import sqlite3
from pathlib import Path
from typing import TYPE_CHECKING
from typing import NamedTuple
from typing import cast

import ethos.adapters.mutation.remediation.guidance as remediation
from ethos.adapters.actor import process_issuer
from ethos.adapters.holder_identity import identity_refusal
from ethos.adapters.mutation.decision import evaluate_mutation
from ethos.adapters.mutation.proof_admission import predecessor_policy_gaps
from ethos.adapters.mutation.proof_admission import proof_attestation
from ethos.adapters.mutation.proof_validation import plan_from_statement
from ethos.adapters.openspec.commitment import admissible_openspec_commitments
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.git import current_branch
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effect_attestation import validated_plan_attestation
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.git_effects import admit_git_effect
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.git_ref_worktrees import worktree_sync_gap
from ethos.adapters.repo.status.bindings import has_changed_paths
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.repo.status.workspace import integration_coordinates
from ethos.adapters.repo.worktree_effects import sync_worktree
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.branch.roles import BranchRolePolicy
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.plan import git_effect_from_plan
from ethos.contracts.proof.plan import proof_acceptance_purpose
from ethos.contracts.semantic import Commitment
from ethos.contracts.value import mutable_json
from ethos.contracts.verdict import report_verdict

if TYPE_CHECKING:
    from ethos.contracts.admission import AdmissionDecision
    from ethos.contracts.semantic import Attestation


class _CandidateTransition(NamedTuple):
    """The admitted candidate transition that one landing executes."""

    policy: BranchRolePolicy
    base_report: dict[str, object]
    candidate_path: Path
    candidate_head: str
    plan: TransitionPlan | None
    attestation: Attestation | None


def apply_land_to_candidate(
    *,
    root: Path,
    authorized: bool,
    expect_head: str | None,
    admitted_decision: AdmissionDecision | None = None,
    identity_transition: bool = False,
    candidate_head: str | None = None,
) -> dict[str, object]:
    current_head = run_git(root, "rev-parse", "HEAD").stdout.strip()
    decision = admitted_decision or evaluate_mutation(
        command="land",
        apply=True,
        authorized=authorized,
        expect_head=expect_head,
        root=root,
        current_head=current_head,
    )
    if decision.verdict != "pass":
        return _blocked(
            load_branch_role_policy(root),
            current_head,
            list(decision.required_gaps),
            remediation=remediation.remediation_for_gaps(decision.required_gaps),
        )
    try:
        transition = _candidate_plan(
            root,
            identity_transition=identity_transition,
            expected_candidate_head=candidate_head,
            admitted_decision=decision,
        )
    except (TypeError, ValueError) as error:
        gaps = _candidate_admission_gaps(error)
        return _blocked(
            load_branch_role_policy(root),
            current_head,
            gaps,
            **({"stderr": str(error)} if gaps[0] != str(error) else {}),
        )
    if isinstance(transition, dict):
        return transition
    policy, _base_report, candidate_path, candidate_head, plan, attestation = transition
    failure: tuple[tuple[str, ...], str] | None = None
    observed_candidate_head = ""
    cas_attempts = 0
    extra: dict[str, object] = {}
    if plan is not None and attestation is None:
        try:
            attestation, failure, observed_candidate_head, cas_attempts = _candidate_cas(
                root=root,
                policy=policy,
                plan=plan,
                candidate_head=candidate_head,
            )
        except ProcessExecutionError as error:
            failure = ((str(error),), str(error))
            unknown = error.observation.get("outcome") != "unchanged"
            extra.update(
                process_failure=error.evidence(),
                verdict="unknown" if unknown else "block",
                state="partial_transition" if unknown else "blocked",
            )
        except (TypeError, ValueError) as error:
            failure = (tuple(_candidate_admission_gaps(error)), str(error))
    if failure is not None or (cas_attempts and attestation is None):
        gaps, stderr = failure or (("candidate_update_failed",), "candidate attestation missing")
        extra["stderr"] = stderr
        if gaps[0].startswith("candidate_cas_"):
            extra["candidate_head"] = observed_candidate_head
            extra["cas_attempts"] = cas_attempts
        return _blocked(
            policy,
            current_head,
            list(gaps),
            path=candidate_path.as_posix(),
            remediation=remediation.remediation_for_gaps(list(gaps)),
            **extra,
        )
    try:
        worktree_attestation = sync_worktree(
            root,
            candidate_path,
            branch=policy.candidate_branch,
            previous=candidate_head,
            head=current_head,
        )
    except ValueError as error:
        return _blocked(
            policy,
            current_head,
            ["candidate_worktree_sync_failed"],
            path=candidate_path.as_posix(),
            stderr=str(error),
            attestation=attestation.model_dump(mode="json") if attestation is not None else {},
        )
    return {
        "verdict": "pass",
        "state": "candidate_validated" if attestation is not None else "candidate_current",
        "branch": policy.candidate_branch,
        "head": current_head,
        "path": candidate_path.as_posix(),
        "attestation": attestation.model_dump(mode="json") if attestation is not None else {},
        "worktree_attestation": worktree_attestation.model_dump(mode="json"),
        "cas_attempts": cas_attempts,
        "required_gaps": [],
    }


def candidate_transition_readiness(
    *,
    root: Path,
    status: dict[str, object] | None = None,
    identity_transition: bool = False,
    candidate_head: str | None = None,
    admitted_decision: AdmissionDecision | None = None,
) -> dict[str, object]:
    """Compile and admit the exact candidate CAS without performing its effect."""
    try:
        transition = _candidate_plan(
            root,
            status=status,
            identity_transition=identity_transition,
            expected_candidate_head=candidate_head,
            admitted_decision=admitted_decision,
        )
    except (TypeError, ValueError) as error:
        policy = load_branch_role_policy(root)
        current_head = run_git(root, "rev-parse", "HEAD").stdout.strip()
        gaps = _candidate_admission_gaps(error)
        return _blocked(
            policy,
            current_head,
            gaps,
            **({"stderr": str(error)} if gaps[0] != str(error) else {}),
        )
    if isinstance(transition, dict):
        return transition
    policy, base_report, candidate_path, _candidate_head, plan, _attestation = transition
    if plan is None:
        return {
            **base_report,
            "state": "candidate_current",
            "effect": {},
            "plan_digest": "",
            "cas_attempts": 0,
        }
    try:
        admit_git_effect(root, plan)
    except (TypeError, ValueError) as error:
        gaps = _candidate_admission_gaps(error)
        return _blocked(
            policy,
            str(base_report["head"]),
            gaps,
            path=candidate_path.as_posix(),
            **({"stderr": str(error)} if gaps[0] != str(error) else {}),
        )
    return {
        **base_report,
        "state": (
            "candidate_materialization_pending"
            if base_report["state"] == "candidate_materialization_pending"
            else "candidate_transition_admitted"
        ),
        "effect": plan.effect,
        "plan_digest": plan.digest,
        "transition_plan": plan.model_dump(mode="json"),
        "cas_attempts": 0,
    }


def _candidate_plan(
    root: Path,
    *,
    status: dict[str, object] | None = None,
    identity_transition: bool = False,
    expected_candidate_head: str | None = None,
    admitted_decision: AdmissionDecision | None = None,
) -> dict[str, object] | _CandidateTransition:
    """Return the block that stops the candidate CAS, or the transition that performs it."""
    policy = load_branch_role_policy(root)
    current_head = run_git(root, "rev-parse", "HEAD").stdout.strip()
    base_report = candidate_base_report(root=root, status=status)
    if (
        base_report.get("required_gaps") == ["candidate_worktree_dirty"]
        and admitted_decision is not None
        and admitted_decision.verdict == "pass"
        and (previous := admitted_decision.subject.expected_state.get("candidate_preimage"))
    ):
        path = Path(str(base_report["path"]))
        if not worktree_sync_gap(
            root,
            paths=(path,),
            branch=policy.candidate_branch,
            ref_head=current_head,
            previous=str(previous),
            head=current_head,
        ):
            base_report = {
                **base_report,
                "verdict": "pass",
                "state": "candidate_materialization_pending",
                "candidate_head": str(previous),
                "required_gaps": [],
            }
    if report_verdict(base_report) != "pass":
        return base_report
    candidate_path = Path(str(base_report["path"]))
    candidate_head = str(base_report["candidate_head"])
    if identity_transition:
        if expected_candidate_head is None:
            message = "repository_identity_transition_target_head_required"
            raise ValueError(message)
        if candidate_head not in {expected_candidate_head, current_head}:
            message = "repository_identity_transition_target_head_changed"
            raise ValueError(message)
        candidate_head = expected_candidate_head
    purpose = proof_acceptance_purpose(
        admitted_decision.subject.expected_state if admitted_decision is not None else {}
    )
    proof, proof_required = proof_attestation(
        root,
        current_head,
        store=local_state_root(root),
        acceptance_purpose=purpose,
    )
    if proof is None:
        return _blocked(policy, current_head, proof_required, path=candidate_path.as_posix())
    if candidate_head != current_head and (
        gaps := predecessor_policy_gaps(root, current_head, proof)
    ):
        return _blocked(policy, current_head, gaps, path=candidate_path.as_posix())
    branch = current_branch(root)
    try:
        lease = leases_by_branch(root).get(branch, {})
    except OSError, sqlite3.Error:
        return _blocked(
            policy, current_head, ["state_store_unreadable"], path=candidate_path.as_posix()
        )
    except (RuntimeError, ValueError) as error:
        # A schema refusal names its own registered code; anything else is a store that cannot be
        # read, never the error's own message.
        gaps = list(refused_gaps(error))
        named = (
            gaps
            if gaps[0].partition(":")[0].startswith("state_schema_")
            else ["state_store_unreadable"]
        )
        return _blocked(policy, current_head, named, path=candidate_path.as_posix())
    # The authority is the encoding of the exact source that the admitted proof carries.
    authority = next(
        (
            commitment
            for commitment in admissible_openspec_commitments(
                root, change_id=_carried_change(root, proof), tree_ref=current_head
            )
            if commitment.digest() == proof.commitment_digest
        ),
        None,
    )
    if authority is None:
        message = "proof_attestation_authority_binding_mismatch"
        raise ValueError(message)
    recovering = base_report.get("state") == "candidate_materialization_pending"
    plan, attestation = (
        _candidate_materialization_plan(
            root,
            policy=policy,
            branch=branch,
            head=current_head,
            previous=candidate_head,
            decision=admitted_decision,
            commitment_digest=proof.commitment_digest,
        )
        if recovering
        else (None, None)
    )
    plan = plan or (
        compile_observed_git_effect(
            root,
            authority,
            policy.candidate_effect(
                branch=branch,
                current_head=current_head,
                candidate_head=candidate_head,
            ),
            head=current_head,
            prior_attestations={"proof": proof.model_dump(mode="json")},
            policy={
                "operation": "candidate.integrate",
                "candidate_branch": policy.candidate_branch,
                "acceptance_purpose": purpose,
            },
            values={
                "operation": "candidate.integrate",
                "lease_generation": lease_generation(lease),
            },
            identity_transition=identity_transition,
        )
        if candidate_head != current_head and not recovering
        else None
    )
    return _CandidateTransition(
        policy, base_report, candidate_path, candidate_head, plan, attestation
    )


def _carried_change(root: Path, proof: Attestation) -> str | None:
    """Name the Change whose Commitment the admitted proof carries, when it carries one."""
    carried = plan_from_statement(proof, root).commitment
    if carried is None:
        return None
    return Commitment.model_validate(mutable_json(carried)).id.removeprefix("change:")


def _candidate_materialization_plan(
    root: Path,
    *,
    policy: BranchRolePolicy,
    branch: str,
    head: str,
    previous: str,
    decision: AdmissionDecision | None,
    commitment_digest: str | None,
) -> tuple[TransitionPlan, Attestation]:
    """Consume exact original effect evidence and re-admit its current materialization."""
    digest = decision.subject.expected_state.get("candidate_recovery_plan") if decision else None
    issuer = process_issuer()
    original = validated_plan_attestation(root, str(digest), issuer=issuer) if digest else None
    if original is None:
        message = "candidate_recovery_plan_unproven"
        raise ValueError(message)
    plan, attestation = original
    if (
        plan.policy.get("transition") != "candidate.integrate"
        or plan.inputs.commitment != commitment_digest
        or git_effect_from_plan(plan)
        != policy.candidate_effect(
            branch=branch,
            current_head=head,
            candidate_head=previous,
        )
    ):
        message = "candidate_recovery_plan_binding_mismatch"
        raise ValueError(message)
    admit_git_effect(root, plan)
    return plan, attestation


_CAS_REFUSAL_CODES = frozenset({"git_effect_cas_mismatch", "git_effect_cas_rejected"})


def _is_retryable_cas_refusal(error: ProcessExecutionError | ValueError) -> bool:
    """Tell a refusal that observed nothing from a Git error that carries the observation."""
    return str(error) in _CAS_REFUSAL_CODES and not isinstance(error, ProcessExecutionError)


def _candidate_cas(
    *,
    root: Path,
    policy: BranchRolePolicy,
    plan: TransitionPlan,
    candidate_head: str,
) -> tuple[Attestation | None, tuple[tuple[str, ...], str] | None, str, int]:
    issuer = process_issuer()
    try:
        return execute_git_effect(root, plan, issuer=issuer), None, "", 1
    except (ProcessExecutionError, ValueError) as error:
        # A rejected compare-and-swap arrives as a Git execution error or a refusal. A Git error
        # carries the observation the outer handler reports, so it always keeps its evidence and
        # propagates; only a refusal, which observed nothing, is retried here.
        if not _is_retryable_cas_refusal(error):
            raise
        observed = run_git(root, "rev-parse", policy.candidate_branch, check=False).stdout.strip()
        if observed != candidate_head:
            return None, (("candidate_cas_stale",), str(error)), observed, 1
        try:
            return execute_git_effect(root, plan, issuer=issuer), None, observed, 2
        except (ProcessExecutionError, ValueError) as retry_error:
            if not _is_retryable_cas_refusal(retry_error):
                raise
            current = run_git(
                root, "rev-parse", policy.candidate_branch, check=False
            ).stdout.strip()
            return None, (("candidate_cas_retry_exhausted",), str(retry_error)), current, 2


def _candidate_admission_gaps(error: Exception) -> list[str]:
    """Name a refused candidate admission: every identity gap it carries, else its one gap."""
    gap = refused_gaps(error)[0]
    known = (
        gap
        if gap
        in {
            "git_effect_permission_denied",
            "git_effect_lease_generation_stale",
            "git_effect_plan_prestate_mismatch",
            "git_effect_plan_prestate_stale",
            "git_effect_repository_identity_mismatch",
            "proof_attestation_authority_binding_mismatch",
        }
        else "candidate_update_failed"
    )
    return identity_refusal(error, otherwise=known)


def _blocked(
    policy: BranchRolePolicy, head: str, gaps: list[str], **extra: object
) -> dict[str, object]:
    """Return a blocked candidate report; `extra` may refine its verdict and state."""
    return {
        "verdict": "block",
        "state": "blocked",
        "branch": policy.candidate_branch,
        "head": head,
        "required_gaps": gaps,
        **extra,
    }


def candidate_base_report(
    *, root: Path, status: dict[str, object] | None = None
) -> dict[str, object]:
    policy = load_branch_role_policy(root)
    current_head = run_git(root, "rev-parse", "HEAD").stdout.strip()
    status = status if status is not None else integration_coordinates(root, policy=policy)
    candidate = cast("dict[str, object]", status["candidate"])

    def fail(gaps: list[str], **extra: object) -> dict[str, object]:
        return _blocked(policy, current_head, gaps, **extra)

    if not candidate["exists"]:
        return fail(["candidate_branch_missing"])
    if not candidate["worktree_exists"]:
        return fail(["candidate_worktree_missing"])
    candidate_path = Path(str(candidate["worktree_path"]))
    if has_changed_paths(candidate_path):
        return fail(
            ["candidate_worktree_dirty"],
            path=candidate_path.as_posix(),
        )
    candidate_head = run_git(root, "rev-parse", policy.candidate_branch, check=False).stdout.strip()
    if not is_ancestor(root, candidate_head, current_head):
        return fail(
            ["candidate_base_stale"],
            candidate_head=candidate_head,
            path=candidate_path.as_posix(),
            remediation=remediation.remediation_for_gaps(["candidate_base_stale"]),
        )
    return {
        "verdict": "pass",
        "state": "candidate_base_current",
        "branch": policy.candidate_branch,
        "head": current_head,
        "candidate_head": candidate_head,
        "path": candidate_path.as_posix(),
        "required_gaps": [],
    }
