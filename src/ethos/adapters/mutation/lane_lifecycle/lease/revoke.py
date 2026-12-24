"""Revoke one exact expired Lease row whose Work Lane ref is absent."""

import sqlite3
from typing import TYPE_CHECKING

from ethos.adapters.mutation.decision import admission_decision
from ethos.adapters.mutation.decision import mutation_envelope
from ethos.adapters.repo.git import current_head
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.repo.status.workspace import workspace_status
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.admission import DecisionBasis
from ethos.contracts.admission import MutationSubject
from ethos.contracts.branch.roles import ROLE_ACCEPTED_ROOT
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.verdict import lease_verdict
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from pathlib import Path


def execute_lease_revoke(*, root: Path, request: LeaseOperationRequest) -> dict[str, object]:
    """Delete one exact expired Lease row once its lane ref is proven absent."""
    repo = repository_root(root)
    status = workspace_status(repo)
    lease = leases_by_branch(repo).get(request.branch, {})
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
        except ValueError as error:
            gaps = [str(error)]
            verdict = lease_verdict(gaps)
        except sqlite3.Error:
            gaps = ["lease_commit_uncertain"]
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
            else "blocked"
        ),
        "branch": request.branch,
        "lease": revoked or lease,
        "revoked": revoked,
        "required_gaps": list(gaps),
        "mutation": mutation_envelope(
            command="lane-lease-revoke",
            apply=request.apply,
            authorized=False,
            expect_head=current_head(repo),
            decision=decision,
        ),
    }
