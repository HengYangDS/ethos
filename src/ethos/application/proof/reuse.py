"""End an executed proof before its gates when this HEAD's proof admission already decides it."""

from collections.abc import Mapping
from typing import TYPE_CHECKING

from ethos.adapters.mutation.proof_admission import proof_attestation
from ethos.adapters.store.state.schema import local_state_root
from ethos.application.proof.report import gap_remedy
from ethos.application.proof.report import proof_next_action
from ethos.application.proof.report import proof_scope_binding
from ethos.result import EthosResult

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.operations.prove import ProofRequest
    from ethos.contracts.plan import TransitionPlan
    from ethos.contracts.semantic import Attestation


def _admitted_proof(
    repo: Path, head: str, plan: TransitionPlan, options: ProofRequest
) -> tuple[Attestation | None, list[str]]:
    """Return the admitted proof this executed run would duplicate, and admission's gaps.

    A current proof of the exact HEAD that binds the plan's Commitment and policy already
    answers the run; proving again would record a second proof under another verifier, which
    admission reads as `contradiction`. Another Commitment's proof is not this plan's answer.
    """
    try:
        store = local_state_root(repo)
    except ValueError as error:
        return None, [str(error)]
    attestation, gaps = proof_attestation(
        repo,
        head,
        store=store,
        change_id=options.change,
        acceptance_purpose=options.acceptance_purpose,
    )
    if gaps or attestation is None:
        return None, gaps
    if (
        attestation.commitment_digest != plan.inputs.commitment
        or attestation.policy_digest != plan.inputs.policy
    ):
        return None, []
    return attestation, []


def _admitted_proof_result(
    options: ProofRequest, plan: TransitionPlan, attestation: Attestation
) -> EthosResult:
    """Report the admitted proof of this HEAD without running a gate or recording a proof."""
    scope_binding = proof_scope_binding(options.scope)
    boundary = (
        "focused" if bool(options.gate) or scope_binding["scope"] != "repository" else "repository"
    )
    artifact = attestation.payload.body.get("artifact")
    head = str(plan.facts.get("head") or "")
    data: dict[str, object] = {
        "executed": False,
        "reused_attestation": attestation.id,
        "boundary": boundary,
        "scope": scope_binding["scope"],
        "scope_binding": scope_binding,
        "attestation": attestation.model_dump(mode="json"),
        "artifact_reference": dict(artifact) if isinstance(artifact, Mapping) else {},
        "checks": [],
        "expected_head": {
            "expected": options.expect_head or "",
            "current": head,
            "matches": options.expect_head is None or options.expect_head == head,
        },
        "transition_plan": plan.model_dump(mode="json"),
    }
    return EthosResult(
        command="prove",
        verdict="pass",
        state="proven",
        summary={
            "objective": options.objective,
            "boundary": boundary,
            "attestation_id": attestation.id,
            "gate_count": 0,
        },
        required_gaps=(),
        diagnostics=(),
        next_action=proof_next_action(options=options, result_state="proven", gaps=(), preview=""),
        data=data,
    )


def settled_proof(repo: Path, options: ProofRequest, plan: TransitionPlan) -> EthosResult | None:
    """Return the admitted proof or contradiction that ends an executed run before its gates."""
    head = str(plan.facts.get("head") or "")
    existing, gaps = _admitted_proof(repo, head, plan, options)
    if existing is not None:
        return _admitted_proof_result(options, plan, existing)
    if "contradiction" in gaps:
        ordered = tuple(gaps)
        return EthosResult(
            command="prove",
            verdict="block",
            state="gapped",
            required_gaps=ordered,
            next_action=gap_remedy(ordered),
        )
    return None
