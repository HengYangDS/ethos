"""Exact renew, resume, and transfer of an existing local Lease."""

import sqlite3
from typing import TYPE_CHECKING

from ethos.adapters.actor import process_actor
from ethos.adapters.holder_identity import identity_basis
from ethos.adapters.holder_identity import lease_identity_gaps
from ethos.adapters.holder_identity import minted_binding
from ethos.adapters.mutation.decision import admission_decision
from ethos.adapters.mutation.decision import mutation_envelope
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import identity_unreadable_diagnostic
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_refusal
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_unavailable_diagnostic
from ethos.adapters.repo.git import current_head
from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.repo.status.workspace import workspace_status
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.lease.lifecycle.transitions import apply_lease_operation
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.admission import DecisionBasis
from ethos.contracts.admission import MutationSubject
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.verdict import lease_verdict
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.coordination import LeaseOperationRequest


_OPERATIONS = {
    "renew": ("renewed", False),
    "resume": ("resumed", True),
    "transfer": ("transferred", False),
}


def execute_lease_operation(*, root: Path, request: LeaseOperationRequest) -> dict[str, object]:
    """Evaluate and optionally apply one exact four-coordinate Lease CAS."""
    repo = repository_root(root)
    status = workspace_status(repo)
    observed = leases_by_branch(repo).get(request.branch, {})
    operation = _OPERATIONS.get(request.operation)
    gaps = _lease_operation_gaps(status, request, observed, operation)
    verdict = lease_verdict(gaps)
    lease: dict[str, object] = {}
    diagnostics: list[dict[str, str]] = []
    if request.apply and verdict == "pass":
        lease, refusal, diagnostics = _applied_operation(repo, request)
        if refusal:
            # The applied gaps decide the verdict: a commit nobody can confirm reduces to
            # `unknown` through `lease_verdict`, never to the block a store refusal earns.
            gaps = refusal
            verdict = lease_verdict(gaps)
    state = (
        operation[0]
        if operation is not None and request.apply and verdict == "pass"
        else "planned"
        if verdict == "pass"
        else "blocked"
    )
    expected_state = {
        "root": repo.resolve().as_posix(),
        "branch": request.branch,
        "holder_ref": request.holder_ref,
        "generation": request.generation,
        "expires_at": request.expires_at,
        "target_holder_ref": request.target_holder_ref,
        "actor_ref": process_actor(),
        "lease_state": str(observed.get("lease_state") or "missing"),
        "head": current_head(repo),
        "tree": current_tree(repo),
    }
    decision = admission_decision(
        subject=MutationSubject(
            action=f"lane.lease.{request.operation}",
            resource=f"refs/heads/{request.branch}",
            expected_state=expected_state,
        ),
        verdict=verdict,
        basis=DecisionBasis(
            enforcement_boundary="local_sqlite_compare_and_swap",
            identity_basis=identity_basis(),
            state_bindings=tuple(expected_state),
            evidence_boundary="fresh_git_and_local_lease_observation",
            verifier_provenance="current_worktree_runner",
            time_basis="evaluation_time",
        ),
        policy_ref=f"lease:{request.operation}",
        required_gaps=gaps,
        why=(state,) if verdict == "pass" else (),
    )
    return {
        "verdict": verdict,
        "state": state,
        "branch": request.branch,
        "lease": lease,
        "required_gaps": list(gaps),
        **({"diagnostics": diagnostics} if diagnostics else {}),
        "mutation": mutation_envelope(
            command=f"lane-lease-{request.operation}",
            apply=request.apply,
            authorized=False,
            expect_head=current_head(repo),
            decision=decision,
        ),
    }


def _applied_operation(
    repo: Path, request: LeaseOperationRequest
) -> tuple[dict[str, object], tuple[str, ...], list[dict[str, str]]]:
    """Bind the caller and write the exact CAS; a refusal names its gaps and diagnostics."""
    try:
        binding = minted_binding()
    except (OSError, ValueError) as error:
        # A caller whose identity cannot be read is a refusal with its registered gap.
        gaps = (f"lease_identity_unavailable:{request.branch}",)
        return {}, gaps, [identity_unreadable_diagnostic(error)]
    try:
        return apply_lease_operation(state_database(repo), request=request, binding=binding), (), []
    except CommitUncertainError as error:
        # A commit that failed may still have reached the file: the caller reads this as an
        # outcome it does not know, never as a refusal the store made.
        return {}, (str(error),), [store_unavailable_diagnostic(error.cause)]
    except sqlite3.Error as error:
        # A store that cannot take the write is named by its registered code.
        gaps, diagnostics = store_refusal(request.branch, error)
        return {}, tuple(gaps), diagnostics
    except ValueError as error:
        return {}, refused_gaps(error), []


def _lease_operation_gaps(
    status: dict[str, object],
    request: LeaseOperationRequest,
    observed: dict[str, object],
    operation: tuple[str, bool] | None,
) -> tuple[str, ...]:
    if operation is None:
        return (f"lease_operation_unknown:{request.operation}",)
    lease_state = str(observed.get("lease_state") or "missing")
    gaps = []
    if status.get("role") != "work_lane":
        gaps.append("work_lane_required")
    if status.get("branch") != request.branch:
        gaps.append("lane_branch_mismatch")
    if gap := _lease_state_gap(lease_state, request.branch, require_expired=operation[1]):
        gaps.append(gap)
    gaps.extend(_current_lease_gaps(request, observed, lease_state))
    if request.operation == "transfer" and not request.target_holder_ref:
        gaps.append("target_holder_ref_required")
    if request.operation == "resume" and request.contrary_decision:
        gaps.append("lease_resume_blocked_by_decision")
    return tuple(dict.fromkeys(gaps))


def _current_lease_gaps(
    request: LeaseOperationRequest, observed: dict[str, object], lease_state: str
) -> list[str]:
    """Compare a readable Lease with the request's coordinates, then the caller with its holder.

    A lane without a readable Lease has no generation to compare, and its state gap refuses it;
    an apply still names who may write it, against the Lease or the request's declared holder.
    """
    gaps: list[str] = []
    if lease_state not in {"missing", "unknown"}:
        expected = (request.branch, request.holder_ref, request.generation, request.expires_at)
        actual = (
            str(observed.get("lane_ref") or observed.get("subject") or ""),
            str(observed.get("holder_ref") or ""),
            integer_value(observed.get("generation")),
            str(observed.get("expires_at") or ""),
        )
        gaps += [] if expected == actual else [f"lease_generation_stale:{request.branch}"]
    if request.apply:
        record = {**observed, "lease_state": lease_state}
        gaps += lease_identity_gaps(record, declared_ref=request.holder_ref, branch=request.branch)
    return gaps


def _lease_state_gap(lease_state: str, branch: str, *, require_expired: bool) -> str:
    if lease_state == "unknown":
        return f"work_lane_lease_unknown:{branch}"
    if lease_state == "missing":
        return f"work_lane_missing_lease:{branch}"
    expected = "expired" if require_expired else "valid"
    if lease_state == expected:
        return ""
    return f"lease_not_expired:{branch}" if require_expired else f"work_lane_lease_expired:{branch}"
