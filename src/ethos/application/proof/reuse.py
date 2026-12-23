"""End an executed proof when this HEAD's proof admission already decides it."""

from collections.abc import Mapping
from typing import TYPE_CHECKING

from ethos.adapters.mutation.proof import assert_proof_execution_source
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


class SettledProofError(ValueError):
    """End a queued run whose HEAD was settled while it waited; `result` is its answer."""

    def __init__(self, result: EthosResult) -> None:
        super().__init__(result.state)
        self.result = result


def _admitted_proof(
    repo: Path, options: ProofRequest, plan: TransitionPlan
) -> tuple[Attestation | None, list[str]]:
    """Return the admitted proof this executed run would duplicate, and admission's gaps.

    A current proof of the exact HEAD that binds the plan's Commitment and policy already
    answers the run; proving again would record a second proof under another verifier, which
    admission reads as `contradiction`. Another Commitment's proof is not this plan's answer.
    """
    values = plan.facts.get("values")
    try:
        store = local_state_root(repo)
    except ValueError as error:
        return None, [str(error)]
    attestation, gaps = proof_attestation(
        repo,
        str(plan.facts.get("head") or ""),
        # Outside a Work Lane the proof serves publication, so it is read as publication reads it.
        # In a lane, the current Lease holder's own proof must still supersede an earlier holder's.
        repository_transition=not (isinstance(values, Mapping) and "lease_generation" in values),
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
    options: ProofRequest,
    plan: TransitionPlan,
    attestation: Attestation,
    notes: tuple[dict[str, object], ...],
) -> EthosResult:
    """Report the admitted proof as it was recorded, with no gate result of this run."""
    statement = attestation.payload.body
    claim, artifact = statement.get("claim"), statement.get("artifact")
    scope_binding = proof_scope_binding(options.scope)
    head = str(plan.facts.get("head") or "")
    data: dict[str, object] = {
        "executed": False,
        "reused_attestation": attestation.id,
        "boundary": statement.get("boundary"),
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
            "objective": claim.get("objective") if isinstance(claim, Mapping) else "",
            "boundary": statement.get("boundary"),
            "attestation_id": attestation.id,
            "gate_count": 0,
        },
        required_gaps=(),
        diagnostics=notes,
        next_action=proof_next_action(options=options, result_state="proven"),
        data=data,
    )


def settled_proof(
    repo: Path,
    options: ProofRequest,
    plan: TransitionPlan,
    notes: tuple[dict[str, object], ...] = (),
) -> EthosResult | None:
    """Return the admitted proof or contradiction that ends an executed run, if one does.

    A proof answers only for the repository scope, for no selected gates, and for a worktree and
    index that equal the commit. Any other request goes on to the gate run, which owns those
    refusals. `notes` are what the run's start already found.
    """
    if options.gate or proof_scope_binding(options.scope)["scope"] != "repository":
        return None
    try:
        assert_proof_execution_source(repo, plan)
    except ValueError:
        return None
    existing, gaps = _admitted_proof(repo, options, plan)
    if existing is not None:
        return _admitted_proof_result(options, plan, existing, notes)
    if "contradiction" in gaps:
        ordered = tuple(gaps)
        return EthosResult(
            command="prove",
            verdict="block",
            state="gapped",
            required_gaps=ordered,
            diagnostics=notes,
            next_action=gap_remedy(ordered),
        )
    return None


def end_when_settled(
    repo: Path,
    options: ProofRequest,
    plan: TransitionPlan,
    notes: tuple[dict[str, object], ...],
) -> None:
    """Raise the answer that another run recorded while this one waited for the proof slot."""
    queued: dict[str, object] = {
        "severity": "note",
        "code": "proof_settled_while_queued",
        "message": (
            "this run's readiness gates passed; another run's proof of this HEAD was recorded "
            "before its other gates started"
        ),
    }
    if (settled := settled_proof(repo, options, plan, (*notes, queued))) is not None:
        raise SettledProofError(settled)
