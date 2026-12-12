"""Read, before a full proof's first gate, what would refuse or void it and what saves a proof."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from typing import TYPE_CHECKING

from ethos.adapters.gates.generated_artifacts import generated_artifact_gate_report
from ethos.adapters.gates.runner import declared_timeout
from ethos.adapters.mutation.remediation.guidance import archive_change_command
from ethos.adapters.mutation.remediation.guidance import lease_command
from ethos.adapters.openspec.archive_readiness import complete_change
from ethos.application.proof.report import gap_remedy
from ethos.contracts.gate_providers import provider_id
from ethos.normalization.coercion import string_sequence
from ethos.repository.paradigm.parameters import seconds
from ethos.repository.policy.gates import identity_providers
from ethos.result import EthosResult

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.adapters.admission.current.resolution import CurrentResolution
    from ethos.contracts.plan import TransitionPlan

_RESIDUE_PROVIDER = "provider.generated-artifacts"
_RESIDUE_ACTION = "remove the generated residue that the note names, then preview the proof again"
_NAMED = 5


@dataclass(frozen=True)
class ProofStart:
    """What a full proof's start found: refusing gaps, notes, and its preview's next action."""

    gaps: tuple[str, ...] = ()
    notes: tuple[dict[str, object], ...] = ()
    next_action: str = ""

    def refusal(self) -> EthosResult | None:
        """Return the proof's refusal when the start found a gap, else nothing."""
        if not self.gaps:
            return None
        return EthosResult(
            command="prove",
            verdict="block",
            state="gapped",
            required_gaps=self.gaps,
            next_action=gap_remedy(self.gaps) or _RESIDUE_ACTION,
        )


def residue_gaps(root: Path, plan: TransitionPlan) -> tuple[str, ...]:
    """Return the residue policy's required gaps when a planned gate runs its provider."""
    names = (name for node in plan.nodes for name in identity_providers(node.command))
    if not any(provider_id(name) == _RESIDUE_PROVIDER for name in names):
        return ()
    return tuple(string_sequence(generated_artifact_gate_report(root).get("required_gaps")))


def proof_horizon(plan: TransitionPlan) -> float:
    """Return the admission bound plus the longest deadline the runner gives a planned gate."""
    rows = plan.policy.get("gates")
    declared = {
        str(row.get("id")): row.get("timeout_seconds")
        for row in (rows if isinstance(rows, list | tuple) else ())
        if isinstance(row, Mapping)
    }
    deadlines = (declared_timeout(_seconds(declared, node.id))[0] for node in plan.nodes)
    return seconds("admission") + max(deadlines, default=0.0)


def _seconds(declared: Mapping[str, object], gate: str) -> int | None:
    value = declared.get(gate)
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def lease_note(
    lease: Mapping[str, object], *, required: bool, horizon: float, now: datetime
) -> dict[str, object] | None:
    """Note a work lane's valid Lease that ends before `horizon` seconds from `now` have passed."""
    if not required or lease.get("lease_state") != "valid":
        return None
    try:
        ends = datetime.fromisoformat(str(lease.get("expires_at")))
    except ValueError:
        return None
    horizon_at = now + timedelta(seconds=horizon)
    if ends.tzinfo is None or ends >= horizon_at:
        return None
    return _note(
        "work_lane_lease_ends_inside_proof",
        f"The Lease ends at {lease['expires_at']}, before {horizon_at.isoformat()}, which is the "
        f"admission bound and the slowest planned gate's deadline ({horizon:.0f} seconds) from "
        "the proof's start; a proof that runs that long is not attested.",
    )


def full_proof_start(
    root: Path,
    resolution: CurrentResolution,
    plan: TransitionPlan,
    *,
    execute: bool,
    now: datetime | None = None,
) -> ProofStart:
    """Refuse residue in an executed proof, else note it; note a short Lease and a done Change."""
    residue = residue_gaps(root, plan)
    if residue and execute:
        return ProofStart(gaps=residue)
    authority = resolution.authority
    lease = lease_note(
        resolution.lease,
        required=authority is not None and authority.required,
        horizon=proof_horizon(plan),
        now=now or datetime.now(UTC),
    )
    change = complete_change(resolution.openspec, with_tasks=True)
    named = ", ".join(residue[:_NAMED]) + (", …" if len(residue) > _NAMED else "")
    notes = (
        _note(
            "generated_artifact_residue_before_proof",
            f"An executed full proof refuses this root before its first gate, with "
            f"{len(residue)} gaps: {named}.",
        )
        if residue
        else None,
        lease,
        _note(
            "openspec_change_complete_unarchived",
            f"Change {change} has every task done and is not archived; archived before this "
            "proof, its archive needs no proof of its own.",
        )
        if change
        else None,
    )
    actions = (
        _RESIDUE_ACTION if residue else "",
        lease_command("renew", root) if lease else "",
        archive_change_command(change, str(plan.facts.get("head") or "")) if change else "",
    )
    return ProofStart(
        notes=tuple(note for note in notes if note is not None),
        next_action=next((action for action in actions if action), ""),
    )


def _note(code: str, message: str) -> dict[str, object]:
    return {"severity": "note", "code": code, "message": message}
