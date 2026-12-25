"""Revoke one exact expired Lease row whose Work Lane ref is absent."""

import sqlite3
from typing import TYPE_CHECKING

from ethos.adapters.mutation.decision import admission_decision
from ethos.adapters.mutation.decision import mutation_envelope
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_refusal
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_unavailable_diagnostic
from ethos.adapters.repo.git import current_head
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.repo.status.workspace import workspace_status
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.admission import DecisionBasis
from ethos.contracts.admission import MutationSubject
from ethos.contracts.branch.roles import ROLE_ACCEPTED_ROOT
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.verdict import lease_verdict
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from pathlib import Path


def _unread_store_report(
    repo: Path,
    request: LeaseOperationRequest,
    gaps: list[str],
    diagnostics: list[dict[str, str]],
) -> dict[str, object]:
    """Report a store whose Lease rows could not be read: a block that deletes nothing."""
    expected_state = {
        "root": repo.as_posix(),
        "branch": request.branch,
        "holder_ref": request.holder_ref,
        "generation": request.generation,
        "expires_at": request.expires_at,
    }
    return {
        "verdict": "block",
        "state": "blocked",
        "branch": request.branch,
        "lease": {},
        "revoked": {},
        "required_gaps": list(gaps),
        "diagnostics": diagnostics,
        "mutation": mutation_envelope(
            command="lane-lease-revoke",
            apply=request.apply,
            authorized=False,
            expect_head=current_head(repo),
            decision=admission_decision(
                subject=MutationSubject(
                    action="lane.lease.revoke",
                    resource=f"refs/heads/{request.branch}",
                    expected_state=expected_state,
                ),
                verdict="block",
                basis=DecisionBasis(
                    enforcement_boundary="local_sqlite_compare_and_swap",
                    identity_basis="accepted_root_and_absent_ref",
                    state_bindings=tuple(expected_state),
                    evidence_boundary="fresh_git_and_local_lease_observation",
                    verifier_provenance="current_worktree_runner",
                    time_basis="evaluation_time",
                ),
                policy_ref="lease:revoke",
                required_gaps=tuple(gaps),
            ),
        ),
    }


def execute_lease_revoke(*, root: Path, request: LeaseOperationRequest) -> dict[str, object]:
    """Delete one exact expired Lease row once its lane ref is proven absent."""
    repo = repository_root(root)
    try:
        status = workspace_status(repo)
        lease = leases_by_branch(repo).get(request.branch, {})
    except sqlite3.Error as error:
        # A store that cannot be read is named by its registered code, as a store that cannot
        # take the write is; nothing is deleted on a state nobody could observe.
        gaps, diagnostics = store_refusal(request.branch, error)
        return _unread_store_report(repo, request, gaps, diagnostics)
    lease_state = str(lease.get("lease_state") or "missing")
    branch_present = bool(ref_head(repo, request.branch, expected=""))
    stale = (
        integer_value(lease.get("generation")) != request.generation
        or str(lease.get("expires_at") or "") != request.expires_at
        or str(lease.get("holder_ref") or "") != request.holder_ref
    )
    gaps = [
        gap
        for failed, gap in (
            (
                status.get("role") != ROLE_ACCEPTED_ROOT,
                "lease_revoke_requires_accepted_root",
            ),
            (branch_present, f"lease_revoke_ref_present:{request.branch}"),
            (lease_state == "unknown", f"work_lane_lease_unknown:{request.branch}"),
            (lease_state == "missing", f"work_lane_missing_lease:{request.branch}"),
            (lease_state == "valid", f"lease_not_expired:{request.branch}"),
            (
                lease_state not in {"missing", "unknown", "valid", "expired"},
                f"work_lane_lease_unknown:{request.branch}",
            ),
            (
                lease_state == "expired" and stale,
                f"lease_generation_stale:{request.branch}",
            ),
        )
        if failed
    ]
    verdict = lease_verdict(gaps)
    revoked: dict[str, object] = {}
    diagnostics: list[dict[str, str]] = []
    if request.apply and verdict == "pass":
        try:
            revoked = revoke_lease(
                state_database(repo),
                request=LeaseOperationRequest(
                    operation="revoke",
                    branch=request.branch,
                    holder_ref=request.holder_ref,
                    generation=request.generation,
                    expires_at=request.expires_at,
                    apply=True,
                ),
            )
        except CommitUncertainError as error:
            # The write may have landed: the caller learns an outcome it does not know, so the
            # report states no lease it cannot confirm, and the store error keeps its diagnostic.
            verdict, gaps = "unknown", list(refused_gaps(error))
            diagnostics = [store_unavailable_diagnostic(error.cause)]
        except sqlite3.Error as error:
            # A store that cannot take the write is named by its registered code.
            gaps, diagnostics = store_refusal(request.branch, error)
            verdict = lease_verdict(gaps)
        except ValueError as error:
            gaps = list(refused_gaps(error))
            verdict = lease_verdict(gaps)
    expected_state = {
        "root": repo.as_posix(),
        "branch": request.branch,
        "holder_ref": request.holder_ref,
        "generation": request.generation,
        "expires_at": request.expires_at,
        "lease_state": lease_state,
        "ref_present": branch_present,
    }
    decision = admission_decision(
        subject=MutationSubject(
            action="lane.lease.revoke",
            resource=f"refs/heads/{request.branch}",
            expected_state=expected_state,
        ),
        verdict=verdict,
        basis=DecisionBasis(
            enforcement_boundary="local_sqlite_compare_and_swap",
            identity_basis="accepted_root_and_absent_ref",
            state_bindings=tuple(expected_state),
            evidence_boundary="fresh_git_and_local_lease_observation",
            verifier_provenance="current_worktree_runner",
            time_basis="evaluation_time",
        ),
        policy_ref="lease:revoke",
        required_gaps=tuple(gaps),
        why=("expired_lease_row_without_ref",) if verdict == "pass" else (),
    )
    return {
        "verdict": verdict,
        "state": (
            "revoked"
            if verdict == "pass" and request.apply
            else "planned"
            if verdict == "pass"
            else "unknown"
            if verdict == "unknown"
            else "blocked"
        ),
        "branch": request.branch,
        # A report names a Lease only when it passed: a refused write confirms none.
        "lease": (revoked or lease) if verdict == "pass" else {},
        "revoked": revoked,
        "required_gaps": list(gaps),
        **({"diagnostics": diagnostics} if diagnostics else {}),
        "mutation": mutation_envelope(
            command="lane-lease-revoke",
            apply=request.apply,
            authorized=False,
            expect_head=current_head(repo),
            decision=decision,
        ),
    }
