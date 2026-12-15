"""Resolve retirement targets and require evidence of retained lane contributions."""

from pathlib import Path
from typing import TYPE_CHECKING
from typing import Literal
from typing import cast

import ethos.adapters.mutation.lane_retirement.effects as effects
from ethos.adapters.mutation.lane_retirement.content import unreviewed_content
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.contracts.branch.roles import ROLE_WORK_LANE
from ethos.normalization.coercion import string_sequence

if TYPE_CHECKING:
    from ethos.contracts.branch.roles import BranchRolePolicy
    from ethos.contracts.retirement import LinkedRetirementRequest


def retirement_target(
    *,
    repo: Path,
    policy: BranchRolePolicy,
    worktrees: list[dict[str, object]],
    leases: dict[str, dict[str, object]],
    request: LinkedRetirementRequest,
    mode: Literal["landed", "superseded"],
    branch: str,
    accepted_head: str,
) -> tuple[list[dict[str, object]], dict[str, object]]:
    candidates = [
        item
        for item in worktrees
        if (
            policy.is_topic_branch(str(item["branch"]))
            if request.branch is not None
            and (mode == "landed" or request.absorbed_by.startswith("refs/heads/"))
            else item["role"] == ROLE_WORK_LANE
        )
        and ((mode == "landed" and request.branch is None) or item["branch"] == branch)
    ]
    lanes = [
        _with_archive_absorption(
            repo,
            effects.lane(
                repo,
                item,
                leases,
                accepted_head=accepted_head,
                mode=mode,
                retained=request.absorbed_by.startswith("refs/heads/"),
            ),
            accepted_head,
        )
        for item in candidates
    ]
    for lane in lanes:
        gaps = string_sequence(lane["required_gaps"])
        try:
            lane["unreviewed_content"] = unreviewed_content(Path(str(lane["path"])))
            if lane["unreviewed_content"]:
                gaps.append("retirement_content_review_required")
        except OSError, RuntimeError, ValueError:
            gaps.append("retirement_content_observation_unavailable")
        lane.update(required_gaps=gaps, retire_ready=not gaps)
    if lanes or mode == "landed":
        return lanes, lanes[0] if lanes else {}
    lane = _unbound_retirement_target(
        policy=policy,
        worktrees=worktrees,
        leases=leases,
        branch=branch,
        path=(request.path or "").strip(),
        head=(effects.output(repo, "rev-parse", "--verify", branch) or "") if branch else "",
    )
    return lanes, _with_archive_absorption(repo, lane, accepted_head) if lane else {}


def _names_root(path: str, resolved: Path) -> bool:
    """Whether one worktree row's path resolves to this root; an unresolvable path names none."""
    try:
        return Path(path).resolve() == resolved
    except OSError:
        return False


def lane_branch_at_root(
    *,
    repo: Path,
    policy: BranchRolePolicy,
    worktrees: list[dict[str, object]],
) -> str:
    """Return the Work Lane this root is, by its path else by the branch it has checked out.

    The root form of `lane retire landed` is a projection of the lane linked at that root, so it
    names the lane here once; the branch form and this one then share one verdict. A root that is
    no lane — the accepted root, a detached worktree, a branch with no linked worktree — names none,
    and the admission's own `retire_branch_required` still refuses its apply.
    """
    resolved = repo.resolve()
    for row in worktrees:
        path = str(row.get("path") or "")
        if path and _names_root(path, resolved):
            branch = str(row.get("branch") or "")
            return branch if policy.is_topic_branch(branch) else ""
    branch = (effects.output(repo, "symbolic-ref", "--short", "HEAD") or "").strip()
    if not branch or not policy.is_topic_branch(branch):
        return ""
    linked = any(str(row.get("branch") or "") == branch for row in worktrees)
    return branch if linked else ""


def _unbound_retirement_target(
    *,
    policy: BranchRolePolicy,
    worktrees: list[dict[str, object]],
    leases: dict[str, dict[str, object]],
    branch: str,
    path: str,
    head: str,
) -> dict[str, object]:
    """Compile one exact unbound source without recreating its worktree."""
    if not path:
        return {}
    target = Path(path)
    lease = leases.get(branch, {})
    lease_state = str(lease.get("lease_state") or "missing")
    gaps = _unbound_path_gaps(target, worktrees)
    gaps.extend(
        gap
        for failed, gap in (
            (policy.role_for_branch(branch) != ROLE_WORK_LANE, "superseded_retire_not_work_lane"),
            (not head, "superseded_retire_branch_not_found"),
            (lease_state == "unknown", f"work_lane_lease_unknown:{branch}"),
            (lease_state == "expired", f"work_lane_lease_expired:{branch}"),
            (
                lease_state not in {"valid", "unknown", "expired"},
                f"work_lane_missing_lease:{branch}",
            ),
        )
        if failed
    )
    return {
        "branch": branch,
        "path": target.as_posix(),
        "head": head,
        "lease": {key: value for key, value in lease_generation(lease).items() if key != "lane_ref"}
        | {"mints_authority": False},
        "lease_state": lease_state,
        "recovery_required": True,
        "retire_ready": not gaps,
        "required_gaps": sorted(set(gaps)),
    }


def _unbound_path_gaps(target: Path, worktrees: list[dict[str, object]]) -> list[str]:
    if not target.is_absolute():
        return ["retirement_recovery_path_not_absolute"]
    if target.exists() or target.is_symlink():
        return ["retirement_recovery_path_collision"]
    resolved = target.resolve()
    registered = any(
        path and Path(path).resolve() == resolved
        for row in worktrees
        if (path := str(row.get("path") or ""))
    )
    return ["retirement_recovery_path_registered"] if registered else []


def _with_archive_absorption(
    repo: Path, lane: dict[str, object], accepted_head: str
) -> dict[str, object]:
    mapping = effects.archived_carrier_absorption(
        repo,
        head=str(lane.get("head") or ""),
        accepted_head=accepted_head,
    )
    return {**lane, **({"archive_absorption": mapping} if mapping else {})}


def landed_gaps(
    *,
    branch: str,
    request: LinkedRetirementRequest,
    lanes: list[dict[str, object]],
) -> list[str]:
    gaps = [
        gap
        for failed, gap in (
            (request.branch is not None and not lanes, "retire_branch_not_found"),
            (request.apply and not branch, "retire_branch_required"),
            (request.apply and not request.authorize, "authorization_required"),
        )
        if failed
    ]
    if branch and lanes:
        gaps.extend(map(str, cast("list[object]", lanes[0]["required_gaps"])))
        gaps.extend(effects.holder_gaps(lanes[0]))
        expected = (request.expect_head or "").strip()
        if request.apply and not expected:
            gaps.append("expect_head_required")
        elif request.apply and expected != str(lanes[0]["head"]):
            gaps.append("expect_head_mismatch")
    return gaps


def superseded_gaps(
    *,
    repo: Path,
    policy: BranchRolePolicy,
    request: LinkedRetirementRequest,
    lane: dict[str, object],
    successor: dict[str, object],
    accepted_head: str,
) -> list[str]:
    branch = (request.branch or "").strip()
    reason = request.reason.strip()
    absorbed_by = request.absorbed_by.strip()
    if absorbed_by.startswith("refs/heads/"):
        return _retained_topic_gaps(repo, policy, request, lane)
    gaps = _superseded_target_gaps(repo, policy, branch, lane)
    if lane:
        gaps.extend(_source_lane_gaps(lane, branch=branch, successor=successor))
        gaps.extend(effects.holder_gaps(successor or lane))
    if successor:
        gaps.extend(string_sequence(successor.get("required_gaps")))
    gaps.extend(
        gap
        for failed, gap in (
            (not reason, "retire_reason_required"),
            (not accepted_head, "accepted_head_unavailable"),
            (not absorbed_by, "absorbed_by_required"),
            (
                bool(absorbed_by and absorbed_by != accepted_head and not successor),
                "absorbed_by_not_current_authority_head",
            ),
            (request.apply and not request.authorize, "authorization_required"),
        )
        if failed
    )
    head = str(lane.get("head") or "")
    if gap := _absorption_gap(
        repo,
        source_head=head,
        absorbed_by=absorbed_by,
        accepted_head=accepted_head,
        successor=successor,
        lane=lane,
    ):
        gaps.append(gap)
    expected = (request.expect_head or "").strip()
    if not expected:
        gaps.append("expect_head_required")
    elif head and expected != head:
        gaps.append("expect_head_mismatch")
    return gaps


def _retained_topic_gaps(
    repo: Path,
    policy: BranchRolePolicy,
    request: LinkedRetirementRequest,
    lane: dict[str, object],
) -> list[str]:
    """Admit history retention independently of successor authoring authority."""
    branch, retained = (request.branch or "").strip(), request.absorbed_by.strip()
    head = effects.output(repo, "show-ref", "--verify", "--hash", retained) or ""
    gaps = string_sequence(lane.get("required_gaps"))
    gaps.extend(effects.holder_gaps(lane))
    gaps.extend(
        gap
        for failed, gap in (
            (
                effects.output(repo, "symbolic-ref", "--short", "HEAD") != policy.accepted_branch,
                "retirement_requires_accepted_control_root",
            ),
            (not policy.is_topic_branch(branch), "retirement_target_not_topic"),
            (not lane, "superseded_retire_worktree_not_linked"),
            (not request.reason.strip(), "retire_reason_required"),
            (not request.expect_head, "expect_head_required"),
            (
                bool(request.expect_head and request.expect_head != lane.get("head")),
                "expect_head_mismatch",
            ),
            (not head, "retained_ref_missing"),
            (
                not policy.is_topic_branch(retained.removeprefix("refs/heads/")),
                "retained_ref_not_topic",
            ),
            (retained == f"refs/heads/{branch}", "retained_ref_is_target"),
            (
                effects.output(repo, "symbolic-ref", "--quiet", retained) is not None,
                "retained_ref_symbolic",
            ),
            (
                bool(head and lane and not is_ancestor(repo, str(lane["head"]), head)),
                "retained_ref_does_not_contain_target",
            ),
            (request.apply, "lane_retirement_receipt_required"),
        )
        if failed
    )
    if not gaps:
        lane["retained_history"] = {"ref": retained, "head": head}
    return gaps


def _superseded_target_gaps(
    repo: Path,
    policy: BranchRolePolicy,
    branch: str,
    lane: dict[str, object],
) -> list[str]:
    if not branch:
        return ["superseded_retire_branch_required"]
    if effects.output(repo, "rev-parse", "--verify", branch) is None:
        return ["superseded_retire_branch_not_found"]
    if policy.role_for_branch(branch) != ROLE_WORK_LANE:
        return ["superseded_retire_not_work_lane"]
    return [] if lane else ["superseded_retire_worktree_not_linked"]


def _source_lane_gaps(
    lane: dict[str, object],
    *,
    branch: str,
    successor: dict[str, object],
) -> list[str]:
    gaps = string_sequence(lane.get("required_gaps"))
    if not successor:
        return gaps
    gaps = [gap for gap in gaps if gap != f"work_lane_missing_lease:{branch}"]
    if lane.get("lease_state") != "missing":
        gaps.append("retirement_source_lease_present")
    return gaps


def _absorption_gap(
    repo: Path,
    *,
    source_head: str,
    absorbed_by: str,
    accepted_head: str,
    successor: dict[str, object],
    lane: dict[str, object],
) -> str:
    if not source_head or not absorbed_by:
        return ""
    if absorbed_by == accepted_head:
        return (
            ""
            if effects.absorbed(repo, source_head, accepted_head) or lane.get("archive_absorption")
            else "superseded_lane_not_absorbed_by_accepted"
        )
    if successor and not is_ancestor(repo, source_head, absorbed_by):
        return "superseded_lane_not_absorbed_by_successor"
    return ""


def leased_successor(
    *,
    repo: Path,
    policy: BranchRolePolicy,
    worktrees: list[dict[str, object]],
    leases: dict[str, dict[str, object]],
    target_branch: str,
    absorbed_by: str,
    accepted_head: str,
) -> dict[str, object]:
    """Resolve the current exact leased Work Lane that absorbed a source lane."""
    branch = effects.output(repo, "symbolic-ref", "--short", "HEAD") or ""
    current = next(
        (
            worktree
            for worktree in worktrees
            if worktree["branch"] == branch
            and worktree["role"] == ROLE_WORK_LANE
            and branch != target_branch
            and worktree["head"] == absorbed_by
        ),
        None,
    )
    if current is None or policy.role_for_branch(branch) != ROLE_WORK_LANE:
        return {}
    return effects.lane(
        repo,
        current,
        leases,
        accepted_head=accepted_head,
        mode="superseded",
    )
