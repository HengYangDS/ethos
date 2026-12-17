"""Re-derive signature-only repair evidence from its trusted native prestate."""

import hashlib
import subprocess
from collections.abc import Mapping
from operator import itemgetter
from pathlib import Path
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.commit.admission import commit_policy_report
from ethos.adapters.repo.commit.history import history_repair_coordinates
from ethos.adapters.repo.commit.history import validate_history_repair
from ethos.adapters.repo.git import committed_file_text
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effect_attestation import plan_from_attestation
from ethos.adapters.repo.git_effect_attestation import validate_git_effect_attestation
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.git_object import commit_payload
from ethos.adapters.repo.git_object import equivalent_commit_identity
from ethos.adapters.repo.git_object import observe_commit
from ethos.adapters.repo.git_ref_worktrees import worktree_sync_gap
from ethos.adapters.repo.profile import historical_repository_identity
from ethos.adapters.repo.profile import repository_identity
from ethos.adapters.repo.trust_anchor.verification import verify_commit_trust
from ethos.adapters.repo.worktree_list import raw_worktree_records
from ethos.contracts.branch.roles import RELEASE_MIRROR_ACCEPTED_FF
from ethos.contracts.branch.roles import strict_source_branch_role_policy
from ethos.contracts.outcome import require
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.plan import git_effect_from_plan
from ethos.contracts.semantic import canonical_json_digest
from ethos.contracts.value import mutable_json
from ethos.repository.policy.commit import commit_policy_from_text

if TYPE_CHECKING:
    from ethos.contracts.semantic import Attestation

ATTEMPT = "observation:signature-repair-attempt"
RESULT = "effect:commit-signature"


def signature_coordinates(
    root: Path, old: str, actor: str, new: str = "", *, history: Mapping[str, object] | None = None
) -> dict[str, object]:
    """Derive allowed refs and identity from an unsigned accepted source, not a receipt."""
    source = observe_commit(root, old)
    require(source["verdict"] == "pass", "signature_repair_source_unavailable")
    require(source["object_oid"] == old, "signature_repair_source_not_exact")
    require(
        history is not None or not cast("dict[str, object]", source["signature"])["present"],
        "signature_repair_source_not_unsigned",
    )
    policy_text = committed_file_text(root, old, binding_path("workspace"))
    policy = strict_source_branch_role_policy(
        committed_file_text(root, old, binding_path("release")), policy_text
    )
    signing = commit_policy_from_text(policy_text)
    allowed_heads = {old, new} if new else {old}
    require(
        ref_head(root, policy.accepted_branch) in allowed_heads,
        "signature_repair_accepted_head_stale",
    )
    refs = {f"refs/heads/{policy.accepted_branch}": old}
    if policy.candidate_branch and ref_head(root, policy.candidate_branch) in allowed_heads:
        refs[f"refs/heads/{policy.candidate_branch}"] = old
    if policy.release_mirror == RELEASE_MIRROR_ACCEPTED_FF:
        require(
            ref_head(root, policy.release_branch) in allowed_heads,
            "signature_repair_release_head_stale",
        )
        refs[f"refs/heads/{policy.release_branch}"] = old
    payload = commit_payload(root, old)
    require(bool(payload), "signature_repair_payload_unavailable")
    checked_history = None
    if history is not None:
        backup = cast("Mapping[str, str]", history["backup"])
        checked_history = history_repair_coordinates(
            root,
            old,
            corrections=cast("Mapping[str, object]", history["corrections"]),
            reason=str(history["reason"]),
            backup=Path(backup["path"]),
        )
        require(checked_history == history, "history_repair_coordinates_changed")
    if new:
        if checked_history is not None:
            validate_history_repair(
                root,
                old,
                new,
                corrections=cast("Mapping[str, object]", checked_history["corrections"]),
            )
        else:
            require(equivalent_commit_identity(root, old, new), "signature_repair_payload_changed")
        report = commit_policy_report(root, signing, new, verify_trust=True)
        gaps = cast("list[str]", report["required_gaps"])
        require(not gaps, *gaps)
    return {
        "root": root.as_posix(),
        "common_dir": str(git_common_dir(root)),
        "repository": repository_identity(root, tree_ref=old),
        "actor": actor,
        **({"history": checked_history} if checked_history is not None else {}),
        "old": old,
        "accepted_branch": policy.accepted_branch,
        "policy_sha256": hashlib.sha256(policy_text.encode()).hexdigest(),
        "payload_sha256": hashlib.sha256(payload).hexdigest(),
        "refs": refs,
        "worktrees": sorted(
            (
                {
                    "path": Path(item["worktree"]).resolve().as_posix(),
                    "branch": item["branch"].removeprefix("refs/heads/"),
                }
                for item in raw_worktree_records(root)
                if item.get("branch") in refs
            ),
            key=itemgetter("path"),
        ),
    }


def validate_signature_coordinates(
    root: Path, coordinates: Mapping[str, object], actor: str, new: str = ""
) -> None:
    """Require exact trusted-source coordinates, selected refs and clean worktrees."""
    require(coordinates.get("actor") == actor, "signature_repair_actor_mismatch")
    expected = signature_coordinates(
        root,
        str(coordinates.get("old", "")),
        actor,
        new,
        history=cast("Mapping[str, object] | None", coordinates.get("history")),
    )
    require(
        coordinates == expected,
        "signature_repair_coordinates_mismatch",
    )
    require(
        run_git(root, "branch", "--show-current").stdout.strip() == coordinates["accepted_branch"],
        "signature_repair_accepted_root_required",
    )
    refs = cast("Mapping[str, str]", coordinates["refs"])
    live = {name: ref_head(root, name) for name in refs}
    require(live == refs or (new and set(live.values()) == {new}), "signature_repair_ref_drift")
    old = str(coordinates["old"])
    for item in cast("list[dict[str, str]]", expected["worktrees"]):
        gap = worktree_sync_gap(
            root,
            paths=(Path(item["path"]),),
            branch=item["branch"],
            ref_head=live[f"refs/heads/{item['branch']}"],
            previous=old,
            head=new or old,
        )
        require(not gap, f"signature_repair_{gap}:{item['path']}")


def signature_plan(root: Path, coordinates: Mapping[str, object], new: str) -> TransitionPlan:
    """Compile the sole exact signature-repair CAS plan from validated coordinates."""
    effect = GitEffect(
        updates={
            name: GitRefUpdate(expected=old, desired=new)
            for name, old in cast("Mapping[str, str]", coordinates["refs"]).items()
        }
    )
    return compile_observed_git_effect(
        root,
        None,
        effect,
        head=str(coordinates["old"]),
        policy={"operation": "commit.identity-replace", "actor": coordinates["actor"]},
        values={"signature_repair": dict(coordinates), "replacement": new},
    )


def signature_record_coordinates(record: Attestation) -> dict[str, object]:
    """Validate a repair record's complete internal binding before selecting it."""
    coordinates = mutable_json(record.payload.body.get("coordinates"))
    require(
        isinstance(coordinates, dict)
        and set(coordinates)
        == {
            "root",
            "common_dir",
            "repository",
            "actor",
            "old",
            "accepted_branch",
            "policy_sha256",
            "payload_sha256",
            "refs",
            "worktrees",
        }
        | ({"history"} if "history" in coordinates else set()),
        "signature_repair_evidence_invalid",
    )
    coordinates = cast("dict[str, object]", coordinates)
    digest = canonical_json_digest(coordinates)
    require(
        record.predicate in {ATTEMPT, RESULT}
        and record.payload.kind == record.predicate
        and record.verdict == "pass"
        and record.verifier == coordinates["actor"]
        and record.subject == f"signature-repair:{digest}"
        and record.facts_digest == digest
        and record.policy_digest == coordinates["policy_sha256"]
        and record.commitment_digest is None
        and record.effect_digest is None,
        "signature_repair_evidence_invalid",
    )
    return coordinates


def validate_signature_result(root: Path, result: Attestation, actor: str) -> TransitionPlan:
    """Recompile a recorded result rather than trusting its hashes or claimed permission."""
    coordinates = signature_record_coordinates(result)
    new = result.payload.body.get("replacement")
    require(isinstance(new, str) and new, "signature_repair_evidence_invalid")
    validate_signature_coordinates(root, coordinates, actor, cast("str", new))
    plan = TransitionPlan.model_validate(mutable_json(result.payload.body.get("plan")))
    expected = signature_plan(root, coordinates, cast("str", new))
    require(
        result.predicate == RESULT
        and result.plan_digest == plan.digest == expected.digest
        and result.payload.body.get("plan_digest") == expected.digest
        and plan == expected,
        "signature_repair_plan_mismatch",
    )
    return plan


def observe_signature_effects(
    root: Path, coordinates: Mapping[str, object], new: str
) -> dict[str, object]:
    """Observe native postconditions after an attempt without authorizing another effect."""
    report: dict[str, object] = {
        "signed_object": "unknown",
        "selected_refs": "unknown",
        "refs": {},
        "worktrees": [],
    }
    try:
        if new:
            exists = run_git(root, "cat-file", "-e", f"{new}^{{commit}}", check=False)
            report["signed_object"] = "observed" if not exists.returncode else "unknown"
        old = str(coordinates["old"])
        refs = cast("Mapping[str, str]", coordinates["refs"])
        live = {name: ref_head(root, name) for name in refs}
        report["refs"] = live
        report["selected_refs"] = (
            "observed"
            if new and set(live.values()) == {new}
            else "pending"
            if live == refs
            else "diverged"
        )
        worktrees = []
        report["worktrees"] = worktrees
        for item in cast("list[dict[str, str]]", coordinates["worktrees"]):
            head = live[f"refs/heads/{item['branch']}"]
            gap = worktree_sync_gap(
                root,
                paths=(Path(item["path"]),),
                branch=item["branch"],
                ref_head=head,
                previous=old,
                head=new or old,
            )
            worktrees.append(
                {
                    "path": item["path"],
                    "state": "blocked" if gap else "observed" if head == new else "pending",
                    "gap": gap,
                }
            )
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        report["observation_error"] = str(error)
    return report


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
    history = coordinates.get("history")
    if isinstance(history, dict):
        mapping = validate_history_repair(
            root,
            old,
            new,
            corrections=cast("Mapping[str, object]", history["corrections"]),
        )
    else:
        require(equivalent_commit_identity(root, old, new), "signature_repair_payload_changed")
        require(
            verify_commit_trust(root, new)["verdict"] == "pass",
            "signature_repair_signature_untrusted",
        )
        mapping = {old: new}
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
        candidates = corrections if isinstance(corrections, Mapping) else (coordinates.get("old"),)
        if any(isinstance(c, str) and is_ancestor(root, c, proposed_commit) for c in candidates):
            replacements.append(replacement)
    return replacements


def superseded_history_gaps(
    root: Path,
    proposed_commit: str,
    *,
    accepted: tuple[str, ...] = (),
    introduced: tuple[str, ...] | None = None,
) -> list[str]:
    """Name superseded repair objects the proposed history introduces beyond accepted prefixes.

    `introduced` is the range owner's own walk of that exact set; without it the same walk runs
    here over the `accepted` prefixes and a failed walk names no gaps.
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
    if introduced is None:
        excludes = [f"^{base}" for base in accepted if base]
        walk = run_git(root, "rev-list", proposed_commit, *excludes, check=False, observation=True)
        if walk.returncode:
            return []
        introduced = tuple(walk.stdout.splitlines())
    reachable = set(introduced)
    return sorted(f"commit_range_superseded_history:{commit}" for commit in superseded & reachable)
