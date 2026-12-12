"""Read, before a full proof's first gate, what would refuse or void it and what saves a proof."""

import shlex
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from typing import TYPE_CHECKING

from ethos.adapters.gates.generated_artifacts import generated_artifact_gate_report
from ethos.adapters.gates.runner import gate_timeout
from ethos.adapters.mutation.remediation.guidance import archive_recovery_command
from ethos.adapters.openspec.archive_readiness import complete_change
from ethos.adapters.repo.gate_policy import resolve_gate_policy
from ethos.application.proof.report import gap_remedy
from ethos.contracts.gate_providers import provider_id
from ethos.normalization.coercion import string_sequence
from ethos.repository.paradigm.parameters import seconds
from ethos.result import EthosResult

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.adapters.admission.current.resolution import CurrentResolution
    from ethos.contracts.gates import Gate
    from ethos.contracts.plan import TransitionPlan

_RESIDUE_PROVIDER = "provider.generated-artifacts"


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
            next_action=gap_remedy(self.gaps) or "repair the reported repository policy",
        )


def planned_gates(root: Path, plan: TransitionPlan) -> tuple[Gate, ...]:
    """Return the declared gates that the admitted plan runs, with their providers."""
    planned = {node.id for node in plan.nodes}
    return tuple(gate for gate in resolve_gate_policy(root, full=True).gates if gate.id in planned)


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
    if ends >= horizon_at:
        return None
    return {
        "severity": "note",
        "code": "work_lane_lease_ends_inside_proof",
        "message": (
            f"The Lease ends at {lease['expires_at']}, before {horizon_at.isoformat()}, which is "
            f"the admission bound and the slowest planned gate's deadline ({horizon:.0f} seconds) "
            "from the proof's start; a proof that runs that long is not attested."
        ),
    }


def full_proof_start(
    root: Path,
    resolution: CurrentResolution,
    plan: TransitionPlan,
    *,
    now: datetime | None = None,
) -> ProofStart:
    """Refuse residue that the gates would refuse; note a short Lease and a complete Change."""
    gates = planned_gates(root, plan)
    if any(provider_id(name) == _RESIDUE_PROVIDER for gate in gates for name in gate.providers):
        gaps = tuple(string_sequence(generated_artifact_gate_report(root).get("required_gaps")))
        if gaps:
            return ProofStart(gaps=gaps)
    authority = resolution.authority
    horizon = seconds("admission") + max((gate_timeout(gate)[0] for gate in gates), default=0.0)
    lease = lease_note(
        resolution.lease,
        required=authority is not None and authority.required,
        horizon=horizon,
        now=now or datetime.now(UTC),
    )
    change = complete_change(resolution.openspec)
    archive: dict[str, object] | None = (
        {
            "severity": "note",
            "code": "openspec_change_complete_unarchived",
            "message": (
                f"Change {change} has every task done and is not archived; archived before this "
                "proof, its archive needs no proof of its own."
            ),
        }
        if change
        else None
    )
    renew = shlex.join(("ethos", "lane", "lease", "renew", "--root", str(root), "--json"))
    head = str(plan.facts.get("head") or "")
    next_action = renew if lease else archive_recovery_command(change, head) if change else ""
    return ProofStart(
        notes=tuple(note for note in (lease, archive) if note is not None),
        next_action=next_action,
    )
