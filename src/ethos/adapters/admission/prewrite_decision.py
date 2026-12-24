"""The prewrite decision: what a write request is refused for, and how it reports it."""

from typing import TYPE_CHECKING

from ethos.adapters.openspec.template_conformance import TEMPLATE_HEADING_GAP
from ethos.contracts.admission import AdmissionDecision
from ethos.contracts.admission import DecisionBasis
from ethos.contracts.admission import MutationSubject
from ethos.contracts.verdict import Verdict
from ethos.contracts.verdict import report_verdict
from ethos.normalization.coercion import integer_value
from ethos.normalization.coercion import string_sequence

if TYPE_CHECKING:
    from pathlib import Path

_STATE_BINDINGS = (
    "root",
    "role",
    "branch",
    "paths",
    "holder_ref",
    "generation",
    "head",
)


def prewrite_decision(
    root: Path,
    *,
    effective: dict[str, str],
    checked_paths: list[dict[str, object]],
    lease_check: dict[str, object],
    verdict: Verdict,
    gaps: tuple[str, ...],
    index_tree: str = "",
    identity: str = "",
) -> AdmissionDecision:
    branch, role = effective["branch"], effective["role"]
    paths = tuple(
        str(item.get("relative_path") or item.get("path") or "") for item in checked_paths
    )
    return AdmissionDecision(
        verdict=verdict,
        subject=MutationSubject(
            action="lane.prewrite",
            resource=f"{branch}:{','.join(paths)}",
            expected_state={
                "root": root.resolve().as_posix(),
                "role": role,
                "branch": branch,
                "paths": list(paths),
                "holder_ref": str(lease_check.get("holder_ref") or ""),
                "generation": integer_value(lease_check.get("generation")),
                "head": str(lease_check.get("current_head") or ""),
                **({"index_tree": index_tree} if index_tree else {}),
            },
        ),
        policy_refs=("commitment:tracked-write-admission",),
        evidence_refs=("evidence:current-worktree-and-lease-observation",),
        basis=DecisionBasis(
            enforcement_boundary="local_process_guard",
            identity_basis=(identity or "not_observed")
            if lease_check.get("required")
            else "not_required",
            state_bindings=(*_STATE_BINDINGS, "index_tree") if index_tree else _STATE_BINDINGS,
            evidence_boundary="current_local_observation",
            verifier_provenance="current_worktree_runner",
            time_basis="evaluation_time",
        ),
        why=(
            gaps[0]
            if gaps
            else "request_matches_current_local_state"
            if verdict == "pass"
            else "required_fact_unverified",
        ),
        next_action="repair_required_gap" if verdict != "pass" else "",
        required_gaps=gaps,
    )


def editor_root_check(
    *, root: Path, editor_root: Path | None, require_editor_root: bool
) -> dict[str, object]:
    expected = root.resolve()
    actual = editor_root.resolve() if editor_root else None
    matched = actual == expected or (actual is None and not require_editor_root)
    reason = (
        "matched"
        if actual == expected
        else "editor_root_mismatch"
        if actual
        else "editor_root_missing"
        if require_editor_root
        else "not_checked"
    )
    return {
        "verdict": "pass" if matched else "block",
        "required": require_editor_root,
        "expected": expected.as_posix(),
        "actual": actual.as_posix() if actual else "",
        "reason": reason,
    }


def prewrite_gaps(
    *,
    runtime_check: dict[str, object],
    lease_check: dict[str, object],
    editor_check: dict[str, object],
    patch_admission: dict[str, object],
    material_scope: dict[str, object],
    blocked_paths: list[dict[str, object]],
) -> list[str]:
    lease_gaps = (
        string_sequence(lease_check.get("required_gaps")) or [str(lease_check["reason"])]
        if report_verdict(lease_check) != "pass"
        else []
    )
    scope_gaps = material_scope.get("required_gaps")
    checks = (
        *lease_gaps,
        str(runtime_check["reason"]) if report_verdict(runtime_check) != "pass" else "",
        blocked_path_error(blocked_paths),
        str(editor_check["reason"]) if report_verdict(editor_check) != "pass" else "",
        str(patch_admission["reason"]) if report_verdict(patch_admission) != "pass" else "",
        str(scope_gaps[0]) if isinstance(scope_gaps, list) and scope_gaps else "",
    )
    profile = material_scope.get("state") == "profile_repair"
    # A path that template drift closes is refused with the drift, or its reader repairs the path.
    repair_gaps = [
        gap
        for gap in (scope_gaps[1:] if isinstance(scope_gaps, list) else ())
        if profile or str(gap).startswith(TEMPLATE_HEADING_GAP)
    ]
    refusals = patch_admission.get("required_gaps")
    refused = (
        refusals if report_verdict(patch_admission) != "pass" and isinstance(refusals, list) else []
    )
    return list(dict.fromkeys(error for error in (*checks, *refused, *repair_gaps) if error))


def blocked_path_error(blocked_paths: list[dict[str, object]]) -> str:
    reasons = {str(path["reason"]) for path in blocked_paths}
    priority = (
        ("path_invalid_control_character", "prewrite_path_invalid_control_character"),
        ("path_outside_worktree", "prewrite_path_outside_worktree"),
    )
    explicit = next((gap for reason, gap in priority if reason in reasons), "")
    residual = next((reason for reason in reasons if reason != "protected_lane_tracked_write"), "")
    return explicit or residual or ("protected_lane_prewrite_blocked" if blocked_paths else "")
