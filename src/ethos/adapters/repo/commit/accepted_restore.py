"""Re-derive one accepted-ref restore from attested provenance and exact coordinates."""

import hashlib
from operator import itemgetter
from pathlib import Path
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.commit.provenance import accepted_provenance_heads
from ethos.adapters.repo.git import committed_file_text
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.git_ref_worktrees import worktree_sync_gap
from ethos.adapters.repo.profile import repository_identity
from ethos.adapters.repo.worktree_list import raw_worktree_records
from ethos.contracts.branch.roles import strict_source_branch_role_policy
from ethos.contracts.outcome import require
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.semantic import canonical_json_digest
from ethos.contracts.value import mutable_json

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ethos.contracts.semantic import Attestation

RESTORE = "effect:accepted-restore"
_RESTORE_KEYS = frozenset(
    {
        "root",
        "common_dir",
        "repository",
        "actor",
        "old",
        "attested",
        "accepted_branch",
        "candidate_branch",
        "accepted_ref",
        "attestation_id",
        "repair_attestation_ids",
        "policy_sha256",
        "worktrees",
    }
)


def restore_coordinates(root: Path, old: str, actor: str) -> dict[str, object]:
    """Derive the latest attested accepted head and the exact restore coordinates for `old`."""
    require(bool(old), "accepted_restore_accepted_root_required")
    policy_text = committed_file_text(root, old, binding_path("workspace"))
    policy = strict_source_branch_role_policy(
        committed_file_text(root, old, binding_path("release")), policy_text
    )
    accepted_ref = f"refs/heads/{policy.accepted_branch}"
    require(
        run_git(root, "branch", "--show-current").stdout.strip() == policy.accepted_branch,
        "accepted_restore_accepted_root_required",
    )
    candidate_ref = f"refs/heads/{policy.candidate_branch}" if policy.candidate_branch else ""
    heads = accepted_provenance_heads(root, accepted_ref=accepted_ref, candidate_ref=candidate_ref)
    require(bool(heads), "accepted_restore_no_attested_head")
    attested, provenance, _closing = max(heads, key=lambda item: (item[2].issued_at, item[2].id))
    require(attested != old, "accepted_head_already_attested")
    require(ref_head(root, accepted_ref) in {old, attested}, "accepted_restore_ref_drift")
    return {
        "root": root.as_posix(),
        "common_dir": str(git_common_dir(root)),
        "repository": repository_identity(root, tree_ref=old),
        "actor": actor,
        "old": old,
        "attested": attested,
        "accepted_branch": policy.accepted_branch,
        "candidate_branch": policy.candidate_branch,
        "accepted_ref": accepted_ref,
        "attestation_id": provenance.attestation.id,
        "repair_attestation_ids": list(provenance.repair_attestations),
        "policy_sha256": hashlib.sha256(policy_text.encode()).hexdigest(),
        "worktrees": sorted(
            (
                {
                    "path": Path(item["worktree"]).resolve().as_posix(),
                    "branch": item["branch"].removeprefix("refs/heads/"),
                }
                for item in raw_worktree_records(root)
                if item.get("branch") == accepted_ref
            ),
            key=itemgetter("path"),
        ),
    }


def applied_restore(
    root: Path, head: str, actor: str
) -> tuple[dict[str, object], TransitionPlan, Attestation | None] | None:
    """Return a validated restore whose move is done, and its effect record once one is saved."""
    _, attestations = read_attestation_set(root)
    records = sorted(
        (item for item in attestations if item.predicate == RESTORE),
        key=lambda item: (item.issued_at, item.id),
        reverse=True,
    )
    for item in records:
        coordinates = restore_record_coordinates(item)
        if coordinates.get("attested") != head:
            continue
        plan = validate_restore_result(root, item, actor)
        if ref_head(root, str(coordinates["accepted_ref"])) != head:
            continue
        effects = _plan_effects(attestations, plan)
        if not effects:
            return coordinates, plan, None
        if _worktrees_pending(root, coordinates, head) and len(effects) == 1:
            return coordinates, plan, effects[0]
    return None


def _plan_effects(attestations: tuple[Attestation, ...], plan: TransitionPlan) -> list[Attestation]:
    return [
        other
        for other in attestations
        if other.predicate == "effect:git-ref-update" and other.plan_digest == plan.digest
    ]


def _worktrees_pending(root: Path, coordinates: Mapping[str, object], head: str) -> bool:
    worktrees = cast("list[dict[str, str]]", coordinates["worktrees"])
    return any(
        worktree_sync_gap(
            root,
            paths=(Path(worktree["path"]),),
            branch=worktree["branch"],
            ref_head=head,
            previous=head,
            head=head,
        )
        for worktree in worktrees
    )


def validate_restore_coordinates(root: Path, coordinates: Mapping[str, object], actor: str) -> None:
    """Require exact derived coordinates and clean, synchronizable accepted worktrees."""
    require(coordinates.get("actor") == actor, "accepted_restore_actor_mismatch")
    old = str(coordinates.get("old", ""))
    expected = restore_coordinates(root, old, actor)
    require(coordinates == expected, "accepted_restore_coordinates_mismatch")
    attested = str(coordinates["attested"])
    live = ref_head(root, str(coordinates["accepted_ref"]))
    for item in cast("list[dict[str, str]]", coordinates["worktrees"]):
        path = Path(item["path"])
        gap = worktree_sync_gap(
            root,
            paths=(path,),
            branch=item["branch"],
            ref_head=live,
            previous=old,
            head=attested,
        )
        if gap and live == attested:
            gap = worktree_sync_gap(
                root,
                paths=(path,),
                branch=item["branch"],
                ref_head=live,
                previous=attested,
                head=attested,
            )
        require(not gap, f"accepted_restore_{gap}:{item['path']}")


def restore_plan(root: Path, coordinates: Mapping[str, object]) -> TransitionPlan:
    """Compile the sole exact accepted-ref restore CAS plan from validated coordinates."""
    effect = GitEffect(
        updates={
            str(coordinates["accepted_ref"]): GitRefUpdate(
                expected=str(coordinates["old"]), desired=str(coordinates["attested"])
            )
        }
    )
    return compile_observed_git_effect(
        root,
        None,
        effect,
        head=str(coordinates["old"]),
        policy={"operation": "accepted.restore", "actor": coordinates["actor"]},
        values={"accepted_restore": dict(coordinates)},
    )


def restore_record_coordinates(record: Attestation) -> dict[str, object]:
    """Validate a restore record's complete internal binding before selecting it."""
    coordinates = mutable_json(record.payload.body.get("coordinates"))
    require(
        isinstance(coordinates, dict) and set(coordinates) == _RESTORE_KEYS,
        "accepted_restore_evidence_invalid",
    )
    coordinates = cast("dict[str, object]", coordinates)
    digest = canonical_json_digest(coordinates)
    require(
        record.predicate == RESTORE
        and record.payload.kind == RESTORE
        and record.verdict == "pass"
        and record.verifier == coordinates["actor"]
        and record.subject == f"accepted-restore:{digest}"
        and record.facts_digest == digest
        and record.policy_digest == coordinates["policy_sha256"]
        and record.commitment_digest is None
        and record.effect_digest is None,
        "accepted_restore_evidence_invalid",
    )
    return coordinates


def validate_restore_result(root: Path, record: Attestation, actor: str) -> TransitionPlan:
    """Recompile a recorded restore rather than trusting its hashes or claimed permission."""
    coordinates = restore_record_coordinates(record)
    validate_restore_coordinates(root, coordinates, actor)
    plan = TransitionPlan.model_validate(mutable_json(record.payload.body.get("plan")))
    expected = restore_plan(root, coordinates)
    require(
        record.predicate == RESTORE
        and record.plan_digest == plan.digest == expected.digest
        and record.payload.body.get("plan_digest") == expected.digest
        and plan == expected,
        "accepted_restore_plan_mismatch",
    )
    return plan
