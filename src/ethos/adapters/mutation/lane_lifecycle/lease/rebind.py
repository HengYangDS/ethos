"""Authorized rebinding of one unbound Lease generation to the caller's derived identity.

A Lease minted before holder identity was recorded carries no binding and is refused by every
write. Its holder recovers by re-running `lane lease rebind` (preview, then `--authorize --apply`):
the four coordinates stay exactly as they are and the generation gains the binding of the process
that runs the command. Trust-on-first-write is rejected by design, so an apply is admitted only by
the recorded holder's explicit authorization and never by the mere presence of a matching ref.
"""

import sqlite3
from typing import TYPE_CHECKING

from ethos.adapters.actor import process_actor
from ethos.adapters.holder_identity import declared_identity_gap
from ethos.adapters.holder_identity import minted_binding
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.store.state.lease.lifecycle.effects import rebind_lease
from ethos.adapters.store.state.schema import state_database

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
    minted = None if already else minted_binding()
    gaps = list(
        _rebind_gaps(request, observed, authorize=authorize, already=already, minted=minted)
    )
    verdict = "unknown" if any("unknown" in gap for gap in gaps) else "block" if gaps else "pass"
    lease: dict[str, object] = observed if verdict == "pass" else {}
    if request.apply and verdict == "pass" and not already:
        try:
            lease = rebind_lease(state_database(repo), request=request, binding=minted)
        except (sqlite3.Error, ValueError) as error:
            verdict, gaps = "block", [str(error)]
    state = (
        "already_bound"
        if verdict == "pass" and already
        else "rebound"
        if verdict == "pass" and request.apply
        else "planned"
        if verdict == "pass"
        else "blocked"
    )
    return {
        "verdict": verdict,
        "state": state,
        "branch": request.branch,
        "lease": lease,
        "required_gaps": gaps,
    }


def _rebind_gaps(
    request: LeaseOperationRequest,
    observed: dict[str, object],
    *,
    authorize: bool,
    already: bool,
    minted: HolderBinding | None,
) -> tuple[str, ...]:
    lease_state = str(observed.get("lease_state") or "missing")
    expected = {
        "lane_ref": request.branch,
        "holder_ref": request.holder_ref,
        "generation": request.generation,
        "expires_at": request.expires_at,
    }
    contradiction = declared_identity_gap(request.holder_ref)
    checks = (
        (lease_state in {"valid", "expired"}, "lease_rebind_lease_unknown"),
        (lease_generation(observed) == expected, "lease_rebind_generation_drift"),
    )
    gaps = [gap for valid, gap in checks if not valid]
    if already:
        return tuple(gaps)
    gaps.extend(
        gap
        for valid, gap in (
            (process_actor() == request.holder_ref, "lease_rebind_actor_mismatch"),
            (not contradiction, contradiction),
            (not request.apply or authorize, "authorization_required"),
            (minted is not None, "lease_binding_unavailable"),
        )
        if not valid
    )
    return tuple(gaps)
