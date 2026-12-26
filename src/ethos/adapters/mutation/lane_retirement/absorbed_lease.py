"""Expired Lease row handling for absorbed-ref retirement."""

import sqlite3
from typing import TYPE_CHECKING

from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_refusal
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.outcome import os_error_gap
from ethos.contracts.outcome import refused_gaps
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from pathlib import Path


def absorbed_lease(repo: Path, branch: str) -> tuple[dict[str, object], str, str]:
    """Return the observed row, its state and the gap a row in another state leaves."""
    lease = leases_by_branch(repo).get(branch, {}) if branch else {}
    state = str(lease.get("lease_state") or "missing")
    gap = "" if state in {"missing", "expired"} else f"absorbed_ref_lease_{state}"
    return lease, state, gap


def lease_drift_gap(repo: Path, branch: str, lease_state: str, lease: dict[str, object]) -> str:
    """Require the observed row to match the state and coordinates the preview admitted."""
    observed = leases_by_branch(repo).get(branch, {})
    observed_state = str(observed.get("lease_state") or "missing")
    if lease_state == "missing":
        return "" if observed_state == "missing" else "absorbed_ref_lease_appeared"
    same = (
        observed_state == "expired"
        and str(observed.get("holder_ref") or "") == str(lease.get("holder_ref") or "")
        and str(observed.get("expires_at") or "") == str(lease.get("expires_at") or "")
        and integer_value(observed.get("generation")) == integer_value(lease.get("generation"))
    )
    return "" if same else "absorbed_ref_lease_drift"


def revoke_expired_lease(
    repo: Path, branch: str, lease: dict[str, object]
) -> tuple[list[str], Exception | None]:
    """Revoke the exact expired row after the ref deletion; return the gaps and cause of a failure.

    The first gap is the retirement's own code and the next names the cause the Lease store gave,
    so the report says why the row survived; a commit nobody can confirm is one of those causes.
    """
    try:
        revoke_lease(
            state_database(repo),
            request=LeaseOperationRequest(
                operation="revoke",
                branch=branch,
                holder_ref=str(lease.get("holder_ref") or ""),
                generation=integer_value(lease.get("generation")),
                expires_at=str(lease.get("expires_at") or ""),
                apply=True,
            ),
        )
    except CommitUncertainError as error:
        return ["absorbed_ref_lease_revoke_failed", *refused_gaps(error)], error
    except sqlite3.Error as error:
        return ["absorbed_ref_lease_revoke_failed", *store_refusal(branch, error)[0]], error
    except OSError as error:
        gap = os_error_gap("absorbed_ref_lease_revoke_failed", error)
        return ["absorbed_ref_lease_revoke_failed", gap], error
    except ValueError as error:
        return ["absorbed_ref_lease_revoke_failed", *refused_gaps(error)], error
    return [], None
