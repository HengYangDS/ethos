"""Resolve accepted commit provenance across validated identity-only ref repairs."""

from collections.abc import Mapping
from typing import TYPE_CHECKING
from typing import NamedTuple

from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.commit.signature import completed_signature_repair
from ethos.adapters.repo.git import current_branch
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git_effect_attestation import compensated
from ethos.adapters.repo.git_effect_attestation import plan_from_attestation
from ethos.adapters.repo.git_effect_attestation import validate_git_effect_attestation
from ethos.contracts.branch.roles import ROLE_WORK_LANE
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.outcome import instance
from ethos.contracts.plan import git_effect_from_plan

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ethos.contracts.plan import TransitionPlan
    from ethos.contracts.semantic import Attestation


class AcceptedProvenance(NamedTuple):
    """Keep the original proof separate from current coordinates and repair witnesses."""

    plan: TransitionPlan
    attestation: Attestation
    head: str
    previous_head: str
    repair_attestations: tuple[str, ...] = ()

    def projection(self) -> dict[str, object]:
        """Project verified relationships without issuing another Attestation."""
        return {
            "head": self.head,
            "previous_head": self.previous_head,
            "attestation_id": self.attestation.id,
            "plan_digest": self.plan.digest,
            "repair_attestation_ids": list(self.repair_attestations),
        }


def accepted_provenance(
    root: Path, *, accepted_ref: str, candidate_ref: str, head: str
) -> AcceptedProvenance | None:
    """Validate only matching acceptance plans and exact completed ref-repair paths."""
    try:
        _, attestations = read_attestation_set(root)
    except ValueError as error:
        message = "accepted_closeout_effect_invalid"
        raise ValueError(message) from error
    candidates: dict[str, list[Attestation]] = {}
    for attestation in attestations:
        coordinate = _accepted_head(attestation, accepted_ref, candidate_ref)
        if coordinate is not None:
            candidates.setdefault(coordinate, []).append(attestation)
    current = head
    seen: set[str] = set()
    repairs: list[dict[str, object]] = []
    while current not in seen:
        seen.add(current)
        selected = _validated_acceptance(root, candidates.get(current, ()), accepted_ref)
        if selected:
            plan, attestation, previous = selected
            for repair in reversed(repairs):
                mapping = instance(repair["mapping"], Mapping, "signature_repair_record_invalid")
                previous = str(mapping.get(previous, previous))
            return AcceptedProvenance(
                plan,
                attestation,
                head,
                previous,
                tuple(str(repair["attestation_id"]) for repair in reversed(repairs)),
            )
        repair = completed_signature_repair(root, new=current, attestations=attestations)
        if repair is None:
            return None
        refs = instance(repair["refs"], Mapping, "signature_repair_record_invalid")
        previous = str(repair["old"])
        if refs.get(accepted_ref) != previous:
            return None
        repairs.append(repair)
        current = previous
    message = "accepted_closeout_effect_ambiguous"
    raise ValueError(message)


def accepted_provenance_heads(
    root: Path, *, accepted_ref: str, candidate_ref: str
) -> tuple[tuple[str, AcceptedProvenance, Attestation], ...]:
    """Enumerate each validated accepted head with the Attestation that closes its provenance."""
    _, attestations = read_attestation_set(root)
    closing = {item.id: item for item in attestations}
    heads = _candidate_accepted_heads(
        attestations, accepted_ref=accepted_ref, candidate_ref=candidate_ref
    )
    found = []
    for head in sorted(heads):
        provenance = accepted_provenance(
            root, accepted_ref=accepted_ref, candidate_ref=candidate_ref, head=head
        )
        if provenance is None:
            continue
        witness = (
            provenance.repair_attestations[-1]
            if provenance.repair_attestations
            else provenance.attestation.id
        )
        if witness in closing:
            found.append((head, provenance, closing[witness]))
    return tuple(found)


def _candidate_accepted_heads(
    attestations: Iterable[Attestation], *, accepted_ref: str, candidate_ref: str
) -> set[str]:
    heads: set[str] = set()
    for attestation in attestations:
        coordinate = _accepted_head(attestation, accepted_ref, candidate_ref)
        if coordinate is not None:
            heads.add(coordinate)
        elif attestation.predicate == "effect:commit-signature":
            replacement = attestation.payload.body.get("replacement")
            if isinstance(replacement, str) and replacement:
                heads.add(replacement)
    return heads


def _validated_acceptance(
    root: Path, candidates: Iterable[Attestation], accepted_ref: str
) -> tuple[TransitionPlan, Attestation, str] | None:
    """Require one complete canonical proof among the coordinate-matched records."""
    matches = []
    for attestation in candidates:
        try:
            plan = plan_from_attestation(attestation)
            effect = git_effect_from_plan(plan)
            validate_git_effect_attestation(
                root,
                effect,
                attestation,
                issuer=attestation.verifier,
                plan=plan,
                current_postconditions=False,
            )
        except ValueError:
            continue
        matches.append((plan, attestation, effect.updates[accepted_ref].expected))
    if len(matches) > 1:
        message = "accepted_closeout_effect_ambiguous"
        raise ValueError(message)
    return matches[0] if matches else None


def _accepted_head(attestation: Attestation, accepted_ref: str, candidate_ref: str) -> str | None:
    """Filter immutable envelope coordinates; a match still requires full validation."""
    plan = attestation.payload.body.get("plan")
    if attestation.predicate != "effect:git-ref-update" or not isinstance(plan, Mapping):
        return None
    policy, effect = plan.get("policy"), plan.get("effect")
    if not isinstance(policy, Mapping) or not isinstance(effect, Mapping):
        return None
    if policy.get("transition") != "candidate.accept":
        return None
    updates, assertions = effect.get("updates"), effect.get("assertions")
    if not isinstance(updates, Mapping) or not isinstance(assertions, Mapping):
        return None
    update = updates.get(accepted_ref)
    if not isinstance(update, Mapping):
        return None
    head = update.get("desired")
    return head if isinstance(head, str) and assertions.get(candidate_ref) == head else None


def lane_creation_boundary(root: Path, revision: str) -> str:
    """Read the selected lane's native birth without turning it into authority."""
    branch = current_branch(root)
    policy = load_branch_role_policy(root)
    if policy.role_for_branch(branch) != ROLE_WORK_LANE:
        return ""
    ref = f"refs/heads/{branch}"
    _, records = read_attestation_set(root)
    boundaries: set[str] = set()
    for record in records:
        carried = record.payload.body.get("plan")
        declaration = carried.get("policy") if isinstance(carried, Mapping) else None
        if (
            record.predicate != "effect:git-ref-update"
            or not isinstance(declaration, Mapping)
            or declaration.get("transition") != "lane.start"
            or declaration.get("subject") != branch
        ):
            continue
        plan = plan_from_attestation(record)
        effect = git_effect_from_plan(plan)
        validate_git_effect_attestation(
            root, effect, record, issuer=record.verifier, plan=plan, current_postconditions=False
        )
        update = effect.updates.get(ref)
        candidate = str(plan.policy.get("candidate_branch") or "")
        if (
            update is None
            or len(effect.updates) != 1
            or update.expected != "0" * len(update.desired)
            or not candidate
            or set(effect.assertions) != {f"refs/heads/{candidate}"}
            or not effect.assertions[f"refs/heads/{candidate}"].strip("0")
        ):
            raise ValueError
        if is_ancestor(root, update.desired, revision) and not compensated(root, record, records):
            boundaries.add(update.desired)
    if len(boundaries) > 1:
        raise ValueError
    return next(iter(boundaries), "")
