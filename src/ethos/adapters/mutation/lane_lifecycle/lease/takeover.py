"""Accepted authorization and recovery for exact local Lease takeover."""

import sqlite3
from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING

from ethos.adapters.holder_identity import holder_gaps
from ethos.adapters.holder_identity import minted_binding
from ethos.adapters.holder_identity import self_identity_gaps
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import identity_unreadable_diagnostic
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_refusal
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_unavailable_diagnostic
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.repo.dirty.change_provenance import dirty_content_sha256
from ethos.adapters.repo.git import current_head
from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.native_effect_attestation import NativeEffect
from ethos.adapters.repo.native_effect_attestation import issue_native_effect
from ethos.adapters.repo.profile import repository_identity
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.lease.lifecycle.transitions import takeover_lease
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.verdict import lease_verdict
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.coordination import HolderBinding
    from ethos.contracts.coordination import LeaseTakeoverRequest
    from ethos.contracts.semantic import Attestation


def execute_lease_takeover(*, root: Path, request: LeaseTakeoverRequest) -> dict[str, object]:
    """Execute one accepted exact Lease takeover."""
    repo = repository_root(root)
    observed = leases_by_branch(repo).get(request.branch, {})
    expected = _takeover_authorized_state(request)
    recovered = _takeover_already_applied(request, observed)
    gaps = (
        # The applied generation is recognised only by the session it is bound to.
        [
            *_takeover_authorization_gaps(repo, request, expected),
            *holder_gaps(observed, branch=request.branch, actor=request.target_holder_ref),
        ]
        if recovered
        else list(_takeover_gaps(repo, request, observed, expected))
    )
    binding, binding_gaps, identity_diagnostics = _caller_binding(
        request, observed, recovered=recovered
    )
    # The gaps already computed stay beside the binding's: a stale generation is still named when
    # the caller's identity cannot be read.
    gaps = [*gaps, *binding_gaps]
    verdict = lease_verdict(gaps)
    lease: dict[str, object] = observed if recovered else {}
    attestation: Attestation | None = None
    diagnostics: list[dict[str, str]] = [*identity_diagnostics]
    if request.apply and verdict == "pass":
        lease, attestation, refusal, diagnostics = _applied_takeover(
            repo,
            request,
            expected=expected,
            observed=observed,
            recovered=recovered,
            binding=binding,
        )
        if refusal:
            # The applied gaps decide the verdict: a commit nobody can confirm reduces to
            # `unknown` through `lease_verdict`, never to the block a store refusal earns.
            gaps = refusal
            verdict = lease_verdict(gaps)
    state = (
        "taken_over"
        if verdict == "pass" and request.apply
        else "planned"
        if verdict == "pass"
        else "blocked"
    )
    return {
        "verdict": verdict,
        "state": state,
        "branch": request.branch,
        "source_state": request.source_state,
        "lease": lease,
        "attestation": attestation.model_dump(mode="json") if attestation else {},
        "required_gaps": gaps,
        **({"diagnostics": diagnostics} if diagnostics else {}),
    }


def _caller_binding(
    request: LeaseTakeoverRequest, observed: dict[str, object], *, recovered: bool
) -> tuple[HolderBinding | None, list[str], list[dict[str, str]]]:
    """Mint the caller's binding, or name why the new generation cannot be bound to it."""
    try:
        binding = minted_binding()
    except (OSError, ValueError) as error:
        # A caller whose identity cannot be read or validated is a refusal with its registered
        # gap and the error that named it, not an exception at the command boundary. Every other
        # Lease command reports the same diagnostic beside the same refusal.
        return (
            None,
            [f"lease_identity_unavailable:{request.branch}"],
            [identity_unreadable_diagnostic(error)],
        )
    bound = observed.get("holder_binding") or observed.get("holder_binding_unreadable")
    if binding is None and bound and not recovered:
        # A generation bound to one session is replaced only by a caller that can bind the
        # replacement too; a recognised replay replaces nothing and needs no binding. The gap is
        # computed for a preview as well, so preview and apply reach one verdict.
        return None, [f"lease_binding_unavailable:{request.branch}"], []
    return binding, [], []


def _applied_takeover(
    repo: Path,
    request: LeaseTakeoverRequest,
    *,
    expected: dict[str, object],
    observed: dict[str, object],
    recovered: bool,
    binding: HolderBinding | None,
) -> tuple[dict[str, object], Attestation | None, list[str], list[dict[str, str]]]:
    """Write the takeover, or recognise its replay, and attest it; a refusal names its gaps."""
    before = {**expected, **_worktree_state(repo)}
    try:
        lease = (
            observed
            if recovered
            else takeover_lease(state_database(repo), request=request, binding=binding)
        )
    except CommitUncertainError as error:
        # A commit that failed may still have reached the file: the caller reads this as an
        # outcome it does not know, never as a refusal the store made.
        return {}, None, [str(error)], [store_unavailable_diagnostic(error.cause)]
    except sqlite3.Error as error:
        # A store that cannot take the write is named by its registered code.
        gaps, diagnostics = store_refusal(request.branch, error)
        return {}, None, gaps, diagnostics
    except ValueError as error:
        # A transition's own refusal carries a registered code.
        return {}, None, list(refused_gaps(error)), []
    after = {
        "branch": request.branch,
        "holder_ref": request.target_holder_ref,
        "generation": integer_value(lease.get("generation")),
        "expires_at": str(lease.get("expires_at") or ""),
        **_worktree_state(repo),
    }
    attestation = issue_native_effect(
        repo,
        effect=NativeEffect(
            predicate="lane-resolution:takeover",
            operation="takeover",
            command=("ethos", "lane", "lease", "takeover"),
            subject={"branch": request.branch},
            before=before,
            after=after,
        ),
        state="recognized" if recovered else "applied",
        commitment_digest=request.authorization.commitment_digest,
        repository_id=repository_identity(repo),
        issued_at=datetime.now(UTC),
    )
    record_attestations(repo, (attestation,))
    return lease, attestation, [], []


def _worktree_state(repo: Path) -> dict[str, object]:
    return {
        "head": current_head(repo),
        "tree": current_tree(repo),
        "dirty_content_sha256": dirty_content_sha256(repo),
    }


def _takeover_authorized_state(request: LeaseTakeoverRequest) -> dict[str, object]:
    return {
        "branch": request.branch,
        "holder_ref": request.source_holder_ref,
        "generation": request.generation,
        "expires_at": request.expires_at,
        "target_holder_ref": request.target_holder_ref,
        "source_state": request.source_state,
    }


def _takeover_gaps(
    repo: Path,
    request: LeaseTakeoverRequest,
    observed: dict[str, object],
    expected: dict[str, object],
) -> tuple[str, ...]:
    lease_state = str(observed.get("lease_state") or "missing")
    current = {
        "branch": str(observed.get("lane_ref") or observed.get("subject") or ""),
        "holder_ref": str(observed.get("holder_ref") or ""),
        "generation": integer_value(observed.get("generation")),
        "expires_at": str(observed.get("expires_at") or ""),
        "target_holder_ref": request.target_holder_ref,
        "source_state": request.source_state,
    }
    checks = (
        (lease_state in {"valid", "expired"}, f"work_lane_lease_unknown:{request.branch}"),
        (current == expected, "lease_takeover_generation_drift"),
    )
    return tuple(gap for valid, gap in checks if not valid) + _takeover_authorization_gaps(
        repo, request, expected
    )


def _takeover_authorization_gaps(
    repo: Path,
    request: LeaseTakeoverRequest,
    expected: dict[str, object],
) -> tuple[str, ...]:
    authorization = request.authorization
    try:
        _root, attestations = read_attestation_set(repo)
        accepted = next((item for item in attestations if item.id == authorization.id), None)
    except ValueError:
        accepted = None
    now = datetime.now(UTC)
    checks = (
        *((not gap, gap) for gap in self_identity_gaps(request.target_holder_ref, request.branch)),
        (accepted == authorization, "lease_takeover_authorization_unaccepted"),
        (
            authorization.predicate == "lane-resolution:takeover",
            "lease_takeover_authorization_kind",
        ),
        (authorization.verdict == "pass", "lease_takeover_authorization_blocked"),
        (
            authorization.subject == f"git:branch:{request.branch}",
            "lease_takeover_authorization_subject_drift",
        ),
        (
            (authorization.valid_from or authorization.issued_at) <= now
            and (authorization.valid_until is None or now <= authorization.valid_until),
            "lease_takeover_authorization_stale",
        ),
        (
            authorization.payload.body.get("authorization") == expected,
            "lease_takeover_authorization_drift",
        ),
    )
    return tuple(gap for valid, gap in checks if not valid)


def _takeover_already_applied(
    request: LeaseTakeoverRequest,
    observed: dict[str, object],
) -> bool:
    return (
        # A Lease that does not read names no applied generation, whatever its coordinates say.
        str(observed.get("lease_state") or "") in {"valid", "expired"}
        and str(observed.get("lane_ref") or observed.get("subject") or "") == request.branch
        and str(observed.get("holder_ref") or "") == request.target_holder_ref
        and integer_value(observed.get("generation")) == request.generation + 1
    )
