"""Retire linked work lanes through current admission and recovery continuations."""

import shlex
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Literal
from typing import cast

import ethos.adapters.mutation.lane_retirement.effects as effects
from ethos.adapters.actor import ACTOR_STEP
from ethos.adapters.actor import handoff_step
from ethos.adapters.actor import process_actor
from ethos.adapters.holder_identity import identity_basis
from ethos.adapters.holder_identity import identity_step
from ethos.adapters.mutation.decision import admission_decision
from ethos.adapters.mutation.decision import mutation_envelope
from ethos.adapters.mutation.lane_retirement.continuation import content_review_command
from ethos.adapters.mutation.lane_retirement.linked_admission import landed_gaps
from ethos.adapters.mutation.lane_retirement.linked_admission import lane_branch_at_root
from ethos.adapters.mutation.lane_retirement.linked_admission import leased_successor
from ethos.adapters.mutation.lane_retirement.linked_admission import retirement_target
from ethos.adapters.mutation.lane_retirement.linked_admission import superseded_gaps
from ethos.adapters.mutation.lane_retirement.linked_effect import compile_retirement_operation
from ethos.adapters.mutation.lane_retirement.operation import apply_operation
from ethos.adapters.mutation.lane_retirement.operation import persist_operation
from ethos.adapters.mutation.remediation.guidance import remediation_for_gaps
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.repo.status.workspace import workspace_status
from ethos.contracts.admission import DecisionBasis
from ethos.contracts.admission import MutationSubject
from ethos.contracts.branch.roles import BranchRolePolicy
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import refuse
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.verdict import lease_verdict
from ethos.normalization.coercion import string_sequence

if TYPE_CHECKING:
    from ethos.contracts.retirement import LinkedRetirementRequest


def retire_linked_work_lane(
    *,
    root: Path,
    mode: Literal["landed", "superseded"],
    request: LinkedRetirementRequest,
) -> dict[str, object]:
    """Plan or execute one holder-bound linked-lane retirement."""
    repo = repository_root(root)
    status = workspace_status(repo)
    worktrees = cast("list[dict[str, object]]", status["worktrees"])
    policy = load_branch_role_policy(repo)
    branch = (request.branch or "").strip()
    if mode == "landed" and not branch:
        branch = lane_branch_at_root(repo=repo, policy=policy, worktrees=worktrees)
        if branch:
            request = request.model_copy(update={"branch": branch})
    reason = request.reason.strip()
    absorbed_by = request.absorbed_by.strip()
    accepted_head = effects.output(repo, "rev-parse", policy.accepted_branch) or ""
    control_root = effects.control_root(worktrees, repo)
    leases = leases_by_branch(repo)
    lanes, lane = retirement_target(
        repo=repo,
        policy=policy,
        worktrees=worktrees,
        leases=leases,
        request=request,
        mode=mode,
        branch=branch,
        accepted_head=accepted_head,
    )
    successor = _leased_successor(
        mode=mode,
        repo=repo,
        policy=policy,
        worktrees=worktrees,
        leases=leases,
        branch=branch,
        absorbed_by=absorbed_by,
        accepted_head=accepted_head,
    )
    authority = successor or lane
    gaps = _retirement_gaps(
        mode=mode,
        branch=branch,
        request=request,
        lanes=lanes,
        repo=repo,
        policy=policy,
        lane=lane,
        successor=successor,
        accepted_head=accepted_head,
    )
    if request.apply and control_root is None:
        gaps.append("retirement_control_root_unavailable")
    elif not gaps and control_root is not None:
        gaps.extend(
            effects.effect_gaps(
                repo,
                control_root,
                mode=mode,
                policy=policy,
                lane=lane,
                authority_lane=authority,
                accepted_head=accepted_head,
            )
        )
    required_gaps = sorted(set(gaps))

    verdict = lease_verdict(required_gaps)
    if lane:
        lane = {
            **lane,
            "retire_ready": not required_gaps,
            "required_gaps": required_gaps,
        }

    state = _state(mode, verdict)

    def mutation(current_gaps: list[str]) -> dict[str, object]:
        required_holder = effects.holder_ref(authority)
        gaps = tuple(sorted(set(current_gaps)))
        current_verdict = lease_verdict(gaps)
        expected_state = {
            "ref": f"refs/heads/{branch}" if branch else "",
            "head": (request.expect_head or "").strip(),
            "path": (request.path or "").strip(),
            "invocation_holder_ref": process_actor(),
            "required_holder_ref": required_holder,
            "authority_branch": authority.get("branch", ""),
            "authority_head": authority.get("head", ""),
            "accepted_head": accepted_head,
            "lease": authority.get("lease", {}),
            "target_lease": lane.get("lease", {}),
            **({"absorbed_by": absorbed_by, "reason": reason} if mode == "superseded" else {}),
        }
        decision = admission_decision(
            subject=MutationSubject(
                action=f"lane.retire.{mode}",
                resource=f"refs/heads/{branch}" if branch else "work-lane",
                expected_state=expected_state,
            ),
            verdict=current_verdict,
            basis=DecisionBasis(
                enforcement_boundary=(
                    "sqlite_generation_lock_and_git_ref_transaction"
                    if required_holder
                    else "git_ref_and_worktree_transition"
                ),
                # The retirement decides identity whenever it names a lane, even when no holder
                # ref is recorded, so the basis states how that identity was known.
                identity_basis=identity_basis() if (required_holder or branch) else "not_evaluated",
                state_bindings=tuple(expected_state),
                evidence_boundary="current_git_lane_and_lease_observation",
                verifier_provenance="current_runner",
                time_basis="evaluation_time",
            ),
            policy_ref=(
                "openspec/specs/repository-governance/spec.md"
                "#linked-work-lane-retirement-has-one-exact-effect"
                if mode == "landed"
                else "commitment:lane-retire-superseded-admission"
            ),
            required_gaps=gaps,
            why=("ready",) if current_verdict == "pass" else (),
        )
        return mutation_envelope(
            command=f"lane-retire-{mode}",
            apply=request.apply,
            authorized=request.authorize,
            expect_head=request.expect_head,
            decision=decision,
        )

    report: dict[str, object] = {
        "verdict": verdict,
        "state": state,
        "branch": branch,
        "mutation": mutation(required_gaps),
        "required_gaps": required_gaps,
        **({"lanes": lanes} if mode == "landed" else {"lane": lane}),
    }
    report |= _continuation(
        repo,
        mode=mode,
        request=request,
        report=report,
        authority=authority,
    )
    if required_gaps:
        return report
    if not request.apply and not lane.get("retained_history"):
        return report

    operation = compile_retirement_operation(
        cast("Path", control_root),
        mode=mode,
        policy=policy,
        lane=lane,
        authority=authority,
        accepted_head=accepted_head,
        reason=reason,
        actor=process_actor(),
    )
    receipt = persist_operation(cast("Path", control_root), operation)
    effect = apply_operation(
        operation,
        request_receipt=receipt,
        apply=request.apply,
    )
    effect_gaps = string_sequence(effect.get("required_gaps"))
    return report | effect | {"receipt": receipt, "mutation": mutation(effect_gaps)}


def _state(mode: Literal["landed", "superseded"], verdict: str) -> str:
    """Name the report state this mode reaches when its gaps produce this verdict."""
    if verdict != "pass":
        return "blocked" if verdict == "block" else "unknown"
    return "planned" if mode == "landed" else "ready_to_retire_superseded"


def _leased_successor(
    *,
    mode: Literal["landed", "superseded"],
    repo: Path,
    policy: BranchRolePolicy,
    worktrees: list[dict[str, object]],
    leases: dict[str, dict[str, object]],
    branch: str,
    absorbed_by: str,
    accepted_head: str,
) -> dict[str, object]:
    """Lease the successor a superseded retirement names, unless it absorbs into the accepted head.

    A branch ref names a lane that still exists rather than work another lane absorbed, and a
    landed retirement has no successor at all.
    """
    if not (
        mode == "superseded"
        and absorbed_by != accepted_head
        and not absorbed_by.startswith("refs/heads/")
    ):
        return {}
    return leased_successor(
        repo=repo,
        policy=policy,
        worktrees=worktrees,
        leases=leases,
        target_branch=branch,
        absorbed_by=absorbed_by,
        accepted_head=accepted_head,
    )


def _retirement_gaps(
    *,
    mode: Literal["landed", "superseded"],
    branch: str,
    request: LinkedRetirementRequest,
    lanes: list[dict[str, object]],
    repo: Path,
    policy: BranchRolePolicy,
    lane: dict[str, object],
    successor: dict[str, object],
    accepted_head: str,
) -> list[str]:
    """Collect the gaps the selected retirement mode requires before its effect."""
    if mode == "landed":
        return landed_gaps(branch=branch, request=request, lanes=lanes)
    return superseded_gaps(
        repo=repo,
        policy=policy,
        request=request,
        lane=lane,
        successor=successor,
        accepted_head=accepted_head,
    )


def _continuation(
    repo: Path,
    *,
    mode: Literal["landed", "superseded"],
    request: LinkedRetirementRequest,
    report: dict[str, object],
    authority: dict[str, object],
) -> dict[str, object]:
    """Return the sole public continuation owned by linked retirement."""
    gaps = tuple(string_sequence(report.get("required_gaps")))
    step = _identity_step(repo, gaps, authority)
    if step:
        return step
    if "lane_retirement_receipt_required" in gaps:
        return _continuation(
            repo,
            mode=mode,
            request=request.model_copy(update={"apply": False}),
            report={"required_gaps": []},
            authority=authority,
        )
    if gaps == ("retirement_content_review_required",) and request.branch:
        return {
            "next_action": content_review_command(repo, request.branch),
            "user_decision_required": True,
        }
    if gaps:
        return {
            "next_action": _missing_actor_or_status(
                repo, gaps, absorbed_by=request.absorbed_by.strip()
            ),
            "user_decision_required": "authorization_required" in gaps,
        }
    if request.apply:
        return {
            "next_action": f"ethos status --root {shlex.quote(repo.as_posix())} --json",
            "user_decision_required": False,
        }
    parts = ["ethos", "lane", "retire", mode]
    expected_head = request.expect_head
    if mode == "landed" and request.branch and not expected_head:
        expected_head = str(authority.get("head") or "")
    for option, value in (
        ("--branch", request.branch),
        ("--path", request.path if mode == "superseded" else None),
        ("--expect-head", expected_head),
        ("--absorbed-by", request.absorbed_by if mode == "superseded" else None),
        ("--reason", request.reason if mode == "superseded" else None),
    ):
        if value:
            parts.extend((option, shlex.quote(value)))
    if not request.absorbed_by.startswith("refs/heads/"):
        parts.extend(("--authorize", "--apply"))
    parts.extend(("--root", shlex.quote(repo.as_posix()), "--json"))
    return {"next_action": " ".join(parts), "user_decision_required": True}


def _identity_step(
    repo: Path, gaps: tuple[str, ...], authority: dict[str, object]
) -> dict[str, object] | None:
    """Return the step of a refusal about who holds the lane, or none for any other refusal.

    A malformed authority is its caller's defect. It joins the refusal beside the gaps already
    found rather than replacing the report built from them, and the status step the caller can
    still read stays its continuation. Its verdict is read from every gap it names.
    """
    try:
        if "foreign_work_lane_retire_authority_required" in gaps:
            return _foreign_actor_step(repo, gaps, authority)
        return _lane_identity_step(gaps, authority)
    except OutcomeError as error:
        named = (*gaps, *refused_gaps(error))
        return {
            "verdict": lease_verdict(named),
            "required_gaps": list(named),
            "next_action": _missing_actor_or_status(repo, named),
            "user_decision_required": False,
        }


def _lane_identity_step(
    gaps: tuple[str, ...], authority: dict[str, object]
) -> dict[str, object] | None:
    """Return the step for a refusal about the lane's binding, or none for any other refusal."""
    coordinates = _authority_lane(authority)
    if coordinates is None:
        return None
    path, branch, lease = coordinates
    step = identity_step(
        gaps,
        root=path,
        branch=branch,
        lease=lease,
        actor=process_actor(),
    )
    return {"next_action": step, "user_decision_required": True} if step else None


def _authority_lane(
    authority: dict[str, object],
) -> tuple[Path, str, dict[str, object]] | None:
    """Return an authority's lane coordinates, or none when it found no lane.

    An authority is either empty, because the retirement found no lane, or carries the lane's
    exact coordinates. A partly built one is its caller's defect, not a lane this surface found
    nothing for: refusing it keeps the surface from naming a step that cannot be run.
    """
    if not authority:
        return None
    path, branch, lease = (
        authority.get("path"),
        authority.get("branch"),
        authority.get("lease"),
    )
    if (
        not isinstance(path, str)
        or not path
        or not isinstance(branch, str)
        or not branch
        or not isinstance(lease, dict)
    ):
        refuse("work_lane_authority_malformed")
    return Path(path), branch, lease


def _foreign_actor_step(
    repo: Path, gaps: tuple[str, ...], authority: dict[str, object]
) -> dict[str, object]:
    """Return the step of a foreign actor: the handoff, or the refusal's own step without one.

    A Lease whose holder cannot be read names no handoff, and neither does an authority that
    found no lane, which is empty; one whose coordinates cannot be read is refused to
    `_identity_step`, which reports it. The refusal never continues to the retirement that
    refused it.
    """
    handoff = ""
    coordinates = _authority_lane(authority)
    if coordinates is not None:
        path, branch, lease = coordinates
        handoff = handoff_step(path, branch, lease, process_actor())
    return {
        "next_action": handoff or _missing_actor_or_status(repo, gaps),
        "user_decision_required": bool(handoff) or "authorization_required" in gaps,
    }


def _missing_actor_or_status(repo: Path, gaps: tuple[str, ...], *, absorbed_by: str = "") -> str:
    """Return a refusal's step: the actor it lacks, what settles its proofs, else the status."""
    if any(gap.startswith("invocation_actor_missing:") for gap in gaps):
        return ACTOR_STEP
    if absorbed_by and "contradiction" in gaps:
        # The proofs read are those of the absorbing head: the accepted head, or the head of the
        # successor lane that runs this. Any other name is refused before a proof is read.
        remedy = remediation_for_gaps(["contradiction"])[0]["next_action"]
        return f"at {absorbed_by}, which absorbs this lane: {remedy}"
    return f"ethos lane status --root {shlex.quote(repo.as_posix())} --json"
