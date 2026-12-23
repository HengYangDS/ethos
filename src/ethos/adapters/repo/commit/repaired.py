"""Resolve completed repairs for every later reader, from their records and native objects."""

import hashlib
from collections.abc import Mapping
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.commit.history import validate_history_repair
from ethos.adapters.repo.commit.signature import RESULT
from ethos.adapters.repo.commit.signature import signature_record_coordinates
from ethos.adapters.repo.git import ancestry
from ethos.adapters.repo.git import committed_file_text
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git_effect_attestation import plan_from_attestation
from ethos.adapters.repo.git_effect_attestation import validate_git_effect_attestation
from ethos.adapters.repo.git_object import commit_payload
from ethos.adapters.repo.profile import historical_repository_identity
from ethos.contracts.branch.roles import RELEASE_MIRROR_ACCEPTED_FF
from ethos.contracts.branch.roles import strict_source_branch_role_policy
from ethos.contracts.outcome import require
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.plan import git_effect_from_plan
from ethos.contracts.value import mutable_json
from ethos.repository.policy.commit import commit_policy_from_text

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.semantic import Attestation


def completed_signature_repair(
    root: Path, *, new: str, attestations: tuple[Attestation, ...] | None = None
) -> dict[str, object] | None:
    """Resolve repair provenance only after its exact Git effect was durably observed."""
    if attestations is None:
        _, attestations = read_attestation_set(root)
    results = [
        item
        for item in attestations
        if item.predicate == RESULT and item.payload.body.get("replacement") == new
    ]
    if not results:
        return None
    require(len(results) == 1, "signature_repair_evidence_ambiguous")
    result = results[0]
    coordinates = signature_record_coordinates(result)
    _validate_historical_source(root, coordinates)
    plan = TransitionPlan.model_validate(mutable_json(result.payload.body.get("plan")))
    effect = git_effect_from_plan(plan)
    require(
        plan.digest == result.plan_digest == result.payload.body.get("plan_digest")
        and plan.policy.get("transition") == "commit.identity-replace"
        and plan.policy.get("actor") == coordinates["actor"]
        and mutable_json(plan.facts.get("values", {}).get("signature_repair", {})) == coordinates
        and plan.facts.get("values", {}).get("replacement") == new
        and {ref: update.expected for ref, update in effect.updates.items()} == coordinates["refs"]
        and {update.desired for update in effect.updates.values()} == {new},
        "signature_repair_plan_mismatch",
    )
    applied = [
        item
        for item in attestations
        if item.predicate == "effect:git-ref-update" and item.plan_digest == plan.digest
    ]
    if not applied:
        return None
    require(len(applied) == 1, "signature_repair_evidence_ambiguous")
    observed = applied[0]
    require(plan_from_attestation(observed) == plan, "signature_repair_plan_mismatch")
    validate_git_effect_attestation(
        root,
        effect,
        observed,
        issuer=result.verifier,
        plan=plan,
        current_postconditions=False,
    )
    old = str(coordinates["old"])
    history = cast("Mapping[str, object]", coordinates["history"])
    mapping = validate_history_repair(
        root, old, new, corrections=cast("Mapping[str, object]", history["corrections"])
    )
    return {
        "old": old,
        "new": new,
        "mapping": mapping,
        "refs": coordinates["refs"],
        "attestation_id": observed.id,
        "plan_digest": plan.digest,
    }


def _validate_historical_source(root: Path, coordinates: Mapping[str, object]) -> None:
    """Re-derive immutable source obligations; historical records do not choose policy."""
    old = str(coordinates["old"])
    policy_text = committed_file_text(root, old, binding_path("workspace"))
    policy = strict_source_branch_role_policy(
        committed_file_text(root, old, binding_path("release")), policy_text
    )
    # Compiling the source binding keeps a malformed policy from authorizing a repair.
    commit_policy_from_text(policy_text)
    required = {f"refs/heads/{policy.accepted_branch}": old}
    if policy.release_mirror == RELEASE_MIRROR_ACCEPTED_FF:
        required[f"refs/heads/{policy.release_branch}"] = old
    allowed = {
        **required,
        **({f"refs/heads/{policy.candidate_branch}": old} if policy.candidate_branch else {}),
    }
    refs = coordinates["refs"]
    require(
        isinstance(refs, dict)
        and required.items() <= refs.items() <= allowed.items()
        and coordinates["accepted_branch"] == policy.accepted_branch
        and coordinates["repository"] == historical_repository_identity(root, tree_ref=old)
        and coordinates["policy_sha256"] == hashlib.sha256(policy_text.encode()).hexdigest()
        and coordinates["payload_sha256"] == hashlib.sha256(commit_payload(root, old)).hexdigest(),
        "signature_repair_source_coordinates_mismatch",
    )


def repaired_object_provenance(
    root: Path, *, old: str, new: str, ref: str | None = None
) -> dict[str, object] | None:
    """Resolve one exact old object through completed repairs beneath accepted history."""
    _, attestations = read_attestation_set(root)
    records = []
    for item in attestations:
        if item.predicate != RESULT:
            continue
        if ref is not None:
            coordinates = item.payload.body.get("coordinates")
            refs = coordinates.get("refs") if isinstance(coordinates, Mapping) else None
            if not isinstance(refs, Mapping) or ref not in refs:
                continue
        records.append(item)
    validated: dict[str, dict[str, object] | None] = {}
    return _repaired_object_path(
        root,
        old=old,
        head=new,
        records=tuple(records),
        attestations=attestations,
        validated=validated,
        active=frozenset(),
    )


def _repaired_object_path(
    root: Path,
    *,
    old: str,
    head: str,
    records: tuple[Attestation, ...],
    attestations: tuple[Attestation, ...],
    validated: dict[str, dict[str, object] | None],
    active: frozenset[str],
) -> dict[str, object] | None:
    """Compose exact native mappings; each selected repair is verified once per observation."""
    require(head not in active, "signature_repair_evidence_ambiguous")
    matches = []
    for record in records:
        replacement = record.payload.body.get("replacement")
        if not isinstance(replacement, str) or not is_ancestor(root, replacement, head):
            continue
        if replacement not in validated:
            validated[replacement] = completed_signature_repair(
                root, new=replacement, attestations=attestations
            )
        repair = validated[replacement] or {}
        mapping = repair.get("mapping")
        if not isinstance(mapping, Mapping):
            continue
        if old in mapping:
            relation = repair
        else:
            previous = _repaired_object_path(
                root,
                old=old,
                head=str(repair["old"]),
                records=records,
                attestations=attestations,
                validated=validated,
                active=active | {head},
            )
            if previous is None:
                continue
            previous_mapping = cast("Mapping[str, str]", previous["mapping"])
            previous_refs = cast("Mapping[str, str]", previous["refs"])
            current_refs = cast("Mapping[str, str]", repair["refs"])
            relation = {
                **repair,
                "old": previous["old"],
                "mapping": {
                    original: mapping.get(intermediate, intermediate)
                    for original, intermediate in previous_mapping.items()
                },
                "refs": {
                    ref: source for ref, source in previous_refs.items() if ref in current_refs
                },
                "attestation_ids": [
                    *cast(
                        "list[str]",
                        previous.get("attestation_ids", [previous["attestation_id"]]),
                    ),
                    repair["attestation_id"],
                ],
            }
        matches.append(relation)
    require(len(matches) <= 1, "signature_repair_evidence_ambiguous")
    return matches[0] if matches else None


def repaired_peer_ref_provenance(
    root: Path, *, ref: str, old: str, new: str
) -> dict[str, object] | None:
    """Bind one advertised peer prefix to a completed repair of that exact ref."""
    if not ref.startswith("refs/heads/"):
        return None
    repair = repaired_object_provenance(root, old=old, new=new, ref=ref)
    if repair is None:
        return None
    refs = repair["refs"]
    return repair if isinstance(refs, Mapping) and ref in refs else None


def _suspected_ancestry(root: Path, commit: object, proposed_commit: str) -> bool:
    """Whether `commit` reaches the proposal, or the ancestry probe could not answer so."""
    return isinstance(commit, str) and ancestry(root, commit, proposed_commit) is not False


def _suspected_repair_replacements(
    root: Path, proposed_commit: str, attestations: tuple[Attestation, ...]
) -> list[str]:
    """Replacements of completed repairs whose corrected commits the proposed ancestry reaches."""
    replacements: list[str] = []
    for record in attestations:
        body = record.payload.body if record.predicate == RESULT else {}
        coordinates, replacement = body.get("coordinates"), body.get("replacement")
        if not isinstance(coordinates, Mapping) or not isinstance(replacement, str):
            continue
        history = coordinates.get("history")
        corrections = history.get("corrections") if isinstance(history, Mapping) else None
        if isinstance(corrections, Mapping) and any(
            _suspected_ancestry(root, commit, proposed_commit) for commit in corrections
        ):
            replacements.append(replacement)
    return replacements


def superseded_history_gaps(
    root: Path,
    proposed_commit: str,
    *,
    introduced: tuple[str, ...],
) -> list[str]:
    """Name superseded repair objects that the range introduces.

    `introduced` is the range owner's own walk of that exact set; no standalone walk runs here.
    """
    _, attestations = read_attestation_set(root)
    superseded: set[str] = set()
    for replacement in _suspected_repair_replacements(root, proposed_commit, attestations):
        completed = completed_signature_repair(root, new=replacement, attestations=attestations)
        mapping = completed.get("mapping") if completed is not None else None
        if isinstance(mapping, Mapping):
            superseded.update(commit for commit in mapping if isinstance(commit, str))
    if not superseded:
        return []
    reachable = set(introduced)
    return sorted(f"commit_range_superseded_history:{commit}" for commit in superseded & reachable)
