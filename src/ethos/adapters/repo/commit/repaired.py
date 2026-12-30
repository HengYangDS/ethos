"""Resolve completed repairs and rebuilds for every later reader, from their records and objects.

Both answer with one relation: the pairs of rewritten objects and, for each ref, the value that it
had. A rebuild gives every ref its own value and reaches tags off the accepted line, so an object is
found by its pair. A rebuild that was rolled back is no relation.
"""

import hashlib
from collections.abc import Mapping
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.repo.attestation_lifetime import REBUILD_KEY
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.commit.history import conserved_payload_commits
from ethos.adapters.repo.commit.history import validate_history_repair
from ethos.adapters.repo.commit.rebuild.verification import UNDONE
from ethos.adapters.repo.commit.rebuild.verification import Rebuilt
from ethos.adapters.repo.commit.rebuild.verification import recorded_rebuild
from ethos.adapters.repo.commit.rebuild.verification import verified_rebuild
from ethos.adapters.repo.commit.signature import RESULT
from ethos.adapters.repo.commit.signature import signature_plan
from ethos.adapters.repo.commit.signature import signature_record_coordinates
from ethos.adapters.repo.git import ancestry
from ethos.adapters.repo.git import committed_file_text
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git_effect_attestation import compensated
from ethos.adapters.repo.git_effect_attestation import plan_from_attestation
from ethos.adapters.repo.git_effect_attestation import validate_git_effect_attestation
from ethos.adapters.repo.git_object import commit_payload
from ethos.adapters.repo.profile import historical_repository_identity
from ethos.contracts.branch.roles import RELEASE_MIRROR_ACCEPTED_FF
from ethos.contracts.branch.roles import strict_source_branch_role_policy
from ethos.contracts.outcome import present
from ethos.contracts.outcome import require
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.plan import git_effect_from_plan
from ethos.contracts.value import mutable_json
from ethos.contracts.verdict import report_verdict
from ethos.normalization.coercion import string_sequence
from ethos.repository.policy.commit import commit_policy_from_text

if TYPE_CHECKING:
    from collections.abc import Iterator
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
        return _rebuilt_relation(root, new, attestations)
    require(len(results) == 1, "signature_repair_evidence_ambiguous")
    result = results[0]
    coordinates = signature_record_coordinates(result)
    _validate_historical_source(root, coordinates)
    expected = signature_plan(root, coordinates, new)
    stored = result.payload.body.get("plan")
    stored_matches = stored is None or (
        TransitionPlan.model_validate(mutable_json(stored)) == expected
    )
    effect = git_effect_from_plan(expected)
    require(
        expected.digest == result.plan_digest == result.payload.body.get("plan_digest")
        and expected.policy.get("transition") == "commit.identity-replace"
        and expected.policy.get("actor") == coordinates["actor"]
        and mutable_json(expected.facts.get("values", {}).get("signature_repair", {}))
        == coordinates
        and expected.facts.get("values", {}).get("replacement") == new
        and {ref: update.expected for ref, update in effect.updates.items()} == coordinates["refs"]
        and {update.desired for update in effect.updates.values()} == {new}
        and stored_matches,
        "signature_repair_plan_mismatch",
    )
    plan = expected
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
        "accepted_head": rewritten_tip(result),
        "attestation_id": observed.id,
        "plan_digest": plan.digest,
    }


def rewritten_tip(record: Attestation) -> str:
    """Return the accepted head that a repair's or a rebuild's result put in place, if any."""
    if record.predicate != RESULT or record.subject.endswith(UNDONE):
        return ""
    if record.subject.startswith(REBUILD_KEY):
        rebuilt = recorded_rebuild(record)
        return rebuilt.refs[str(rebuilt.coordinates["accepted_ref"])][1]
    return str(record.payload.body.get("replacement") or "")


def _applied_rebuilds(
    root: Path, attestations: tuple[Attestation, ...]
) -> Iterator[tuple[Attestation, Attestation]]:
    """Yield each rebuild's result with its applied effect, unless a later effect reversed it."""
    for result in attestations:
        if not rewritten_tip(result) or not result.subject.startswith(REBUILD_KEY):
            continue
        applied = [
            item
            for item in attestations
            if item.predicate == "effect:git-ref-update" and item.plan_digest == result.plan_digest
        ]
        if len(applied) == 1 and not compensated(root, applied[0], attestations):
            yield result, applied[0]


def applied_rebuild(root: Path, record: str) -> Rebuilt:
    """Verify and return the rebuild that the record at this path authorized and that applies.

    A record path identifies one applied rebuild: a second live one leaves the answer untold.
    """
    _, attestations = read_attestation_set(root)
    results = (result for result, _applied in _applied_rebuilds(root, attestations))
    named = [item for item in results if recorded_rebuild(item).coordinates["record"] == record]
    require(len(named) <= 1, "rebuild_evidence_ambiguous")
    return verified_rebuild(root, present(named[0] if named else None, "rebuild_not_recorded"))


def replaced_original_gaps(root: Path, held: str) -> list[str]:
    """Refuse to replace an original of an applied rebuild: a peer that holds it is the old one."""
    _, attestations = read_attestation_set(root)
    applied = _applied_rebuilds(root, attestations)
    replaced = any(held in recorded_rebuild(result).pairs for result, _applied in applied)
    return ["rebuild_peer_not_empty"] if replaced else []


def rebuilt_retirement_report(
    root: Path, report: dict[str, object], held: str
) -> dict[str, object]:
    """Refuse a retirement report that would delete an original of an applied rebuild."""
    rebuild_gaps = replaced_original_gaps(root, held)
    if not rebuild_gaps:
        return report
    gaps = list(dict.fromkeys((*string_sequence(report.get("required_gaps")), *rebuild_gaps)))
    verdict = "unknown" if report_verdict(report) == "unknown" else "block"
    return {
        **report,
        "verdict": verdict,
        "state": "unknown" if verdict == "unknown" else "blocked",
        "required_gaps": gaps,
        "decision": {
            "action": "block",
            "reason": "rebuild_peer_not_empty",
        },
    }


def _rebuilt_relation(
    root: Path, new: str, attestations: tuple[Attestation, ...]
) -> dict[str, object] | None:
    """Return the relation of the applied rebuild that made this commit or tag."""
    for result, applied in _applied_rebuilds(root, attestations):
        pairs = recorded_rebuild(result).pairs
        old = min((original for original, image in pairs.items() if image == new), default="")
        if old:
            rebuilt = verified_rebuild(root, result)
            return {
                "old": old,
                "new": new,
                "mapping": rebuilt.pairs,
                "refs": {
                    ref: held
                    for ref, (held, _new) in rebuilt.refs.items()
                    if ref.startswith("refs/heads/")
                },
                "accepted_head": rewritten_tip(result),
                "attestation_id": applied.id,
                "plan_digest": result.plan_digest,
            }
    return None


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
    root: Path,
    *,
    old: str,
    new: str,
    ref: str | None = None,
    attestations: tuple[Attestation, ...] | None = None,
    validated: dict[str, dict[str, object] | None] | None = None,
) -> dict[str, object] | None:
    """Resolve one exact old object through completed repairs beneath accepted history.

    A batch passes the attestation set it already read and the repairs it already verified, so each
    reading and each verification is done once per batch.
    """
    if attestations is None:
        _, attestations = read_attestation_set(root)
    records = []
    for item in attestations:
        if item.predicate != RESULT:
            continue
        if ref is not None and not item.subject.startswith(REBUILD_KEY):
            coordinates = item.payload.body.get("coordinates")
            refs = coordinates.get("refs") if isinstance(coordinates, Mapping) else None
            if not isinstance(refs, Mapping) or ref not in refs:
                continue
        records.append(item)
    return _repaired_object_path(
        root,
        old=old,
        head=new,
        records=tuple(records),
        attestations=attestations,
        validated={} if validated is None else validated,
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
        replacement = rewritten_tip(record)
        if not replacement or not is_ancestor(root, replacement, head):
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
    reachable = set(introduced)
    for result, _applied in _applied_rebuilds(root, attestations):
        superseded |= reachable & set(recorded_rebuild(result).pairs)
    if not superseded:
        return []
    return sorted(f"commit_range_superseded_history:{commit}" for commit in superseded & reachable)


def conserved_set(
    root: Path,
    repair: dict[str, object] | None,
    baseline: str,
    proposed: str,
    revisions: tuple[str, ...],
    *,
    creation: bool,
) -> frozenset[str]:
    """Name introduced commits superseded by payload without a repair in a non-ancestral range."""
    if repair is not None or creation or ancestry(root, baseline, proposed) is not False:
        return frozenset()
    return conserved_payload_commits(
        root, baseline=baseline, proposed=proposed, introduced=revisions
    )
