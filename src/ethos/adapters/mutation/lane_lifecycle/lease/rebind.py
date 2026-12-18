"""Authorized rebinding of one unbound Lease generation to the caller's derived identity.

A Lease minted before holder identity was recorded carries no binding and is refused by every
write. Its holder recovers by re-running `lane lease rebind` (preview, then `--authorize --apply`):
the four coordinates stay exactly as they are and the generation gains the binding of the process
that runs the command. Trust-on-first-write is rejected by design, so an apply is admitted only by
the recorded holder's explicit authorization and never by the mere presence of a matching ref: the
recorded ref must name exactly the session the caller's lineage carries. A ref that names another
session, or no session at all, is moved by an authorized takeover instead.
"""

import sqlite3
from typing import TYPE_CHECKING

from ethos.adapters.actor import process_actor
from ethos.adapters.holder_identity import HolderIdentity
from ethos.adapters.holder_identity import holder_gaps
from ethos.adapters.holder_identity import minted_binding
from ethos.adapters.holder_identity import names_own_session
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import identity_unreadable_diagnostic
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_refusal
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_unavailable_diagnostic
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.store.state.lease.lifecycle.effects import rebind_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.verdict import lease_verdict

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.coordination import HolderBinding
    from ethos.contracts.coordination import LeaseOperationRequest


def execute_lease_rebind(
    *, root: Path, request: LeaseOperationRequest, authorize: bool
) -> dict[str, object]:
    """Record the minting process's binding on one unbound generation of the caller's lane."""
    repo = repository_root(root)
    observed = leases_by_branch(repo).get(request.branch, {})
    already = bool(observed.get("holder_binding"))
    minted: HolderBinding | None = None
    identity_gap = ""
    diagnostics: list[dict[str, str]] = []
    if not already:
        try:
            minted = minted_binding()
        except (OSError, ValueError) as error:
            # A caller whose identity cannot be read or validated is a refusal with its
            # registered gap, not an exception at the command boundary.
            identity_gap = f"lease_identity_unavailable:{request.branch}"
            diagnostics = [identity_unreadable_diagnostic(error)]
    gaps = list(
        _rebind_gaps(request, observed, authorize=authorize, already=already, minted=minted)
    )
    if identity_gap:
        gaps = [*gaps, identity_gap]
    verdict = lease_verdict(gaps)
    lease: dict[str, object] = observed
    if request.apply and verdict == "pass" and not already:
        try:
            lease = rebind_lease(state_database(repo), request=request, binding=minted)
        except CommitUncertainError as error:
            # The write may have landed: the caller learns an outcome it does not know, so the
            # report states no lease it cannot confirm, and the store error keeps its diagnostic.
            verdict, gaps = "unknown", list(refused_gaps(error))
            diagnostics = [store_unavailable_diagnostic(error.cause)]
        except sqlite3.Error as error:
            # A store that cannot take the write is named by its registered code.
            verdict = "block"
            gaps, diagnostics = store_refusal(request.branch, error)
        except ValueError as error:
            verdict, gaps = "block", list(refused_gaps(error))
    return {
        "verdict": verdict,
        "state": _rebind_state(verdict, already=already, applied=request.apply),
        "branch": request.branch,
        # A report names a Lease only when it passed: a refused write confirms none.
        "lease": lease if verdict == "pass" else {},
        "required_gaps": gaps,
        **({"diagnostics": diagnostics} if diagnostics else {}),
    }


def _rebind_state(verdict: str, *, already: bool, applied: bool) -> str:
    """Name what the command did: nothing to do, the binding written, a plan, or a refusal."""
    if verdict == "unknown":
        # The write may have landed; saying `blocked` would claim a refusal the store never made.
        return "unknown"
    if verdict != "pass":
        return "blocked"
    if already:
        return "already_bound"
    return "rebound" if applied else "planned"


def _rebind_gaps(
    request: LeaseOperationRequest,
    observed: dict[str, object],
    *,
    authorize: bool,
    already: bool,
    minted: HolderBinding | None,
) -> tuple[str, ...]:
    lease_state = str(observed.get("lease_state") or "missing")
    if lease_state == "missing":
        return (f"work_lane_missing_lease:{request.branch}",)
    expected = {
        "lane_ref": request.branch,
        "holder_ref": request.holder_ref,
        "generation": request.generation,
        "expires_at": request.expires_at,
    }
    checks = (
        (lease_state in {"valid", "expired"}, f"work_lane_lease_unknown:{request.branch}"),
        (lease_generation(observed) == expected, "lease_rebind_generation_drift"),
    )
    gaps = [gap for valid, gap in checks if not valid]
    if already:
        # A bound generation is a no-op only for the session its binding names.
        return (*gaps, *holder_gaps(observed))
    own = minted is not None and names_own_session(
        request.holder_ref, HolderIdentity(minted.runtime, minted.session_id)
    )
    gaps.extend(
        gap
        for valid, gap in (
            (process_actor() == request.holder_ref, f"lease_holder_mismatch:{request.branch}"),
            (minted is None or own, f"lease_rebind_ref_not_own_session:{request.branch}"),
            (not request.apply or authorize, "authorization_required"),
            (minted is not None, f"lease_binding_unavailable:{request.branch}"),
        )
        if not valid
    )
    return tuple(gaps)
