"""Git and lease effects for linked Work Lane retirement."""

import os
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Literal
from typing import cast

from ethos.adapters.actor import process_actor
from ethos.adapters.admission.ref_move_policy import prepared_deletion_gaps
from ethos.adapters.holder_identity import holder_gaps as lease_holder_gaps
from ethos.adapters.holder_identity import self_identity_gaps
from ethos.adapters.mutation.lane_retirement.content import unreviewed_content
from ethos.adapters.mutation.lane_retirement.content import verify_reviewed_content
from ethos.adapters.mutation.lane_retirement.linked_effect import linked_retirement_plan
from ethos.adapters.mutation.lane_retirement.manifest import expanded_content
from ethos.adapters.open_files import observe_open_files
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effects import admit_git_effect
from ethos.adapters.repo.status.bindings import accepted_worktree_root
from ethos.adapters.repo.status.bindings import has_changed_paths
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.contracts.branch.roles import ROLE_ACCEPTED_ROOT
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import refuse
from ethos.contracts.outcome import refused_gaps
from ethos.repository.openspec.identifiers import OPEN_SPEC_ARCHIVE_ROOT
from ethos.repository.openspec.identifiers import parse_archived_change_root

if TYPE_CHECKING:
    from ethos.contracts.branch.roles import BranchRolePolicy
    from ethos.contracts.retirement import OpenFileBoundary
    from ethos.contracts.retirement import RetirementOperation


def output(root: Path, *args: str) -> str | None:
    """Return stdout for one successful read-only Git observation."""
    completed = run_git(root, *args, check=False)
    return completed.stdout.rstrip("\n") if completed.returncode == 0 else None


def absorbed(repo: Path, head: str, accepted_head: str) -> bool:
    if not (base := output(repo, "merge-base", accepted_head, head)):
        return False
    changed = output(repo, "diff", "--name-only", "--no-renames", "-z", base, head)
    if changed is None:
        return False
    paths = [path for path in changed.split("\0") if path]
    return (
        not paths
        or run_git(
            repo, "diff", "--quiet", head, accepted_head, "--", *paths, check=False
        ).returncode
        == 0
    )


def archived_carrier_absorption(
    repo: Path,
    *,
    head: str,
    accepted_head: str,
) -> dict[str, object]:
    """Derive one exact active-to-archive OpenSpec mapping from Git facts."""
    if not is_ancestor(repo, accepted_head, head):
        return {}
    source_paths = _carrier_delta_paths(repo, accepted_head, head)
    roots = {
        "/".join(path.split("/")[:3])
        for path in source_paths
        if path.startswith("openspec/changes/")
        and not path.startswith("openspec/changes/archive/")
        and len(path.split("/")) >= 4
    }
    if len(roots) != 1:
        return {}
    active_root = next(iter(roots))
    if any(path != active_root and not path.startswith(f"{active_root}/") for path in source_paths):
        return {}
    change = active_root.rsplit("/", 1)[-1]
    candidates = _archive_roots(repo, accepted_head, change)
    if len(candidates) != 1:
        return {}
    archive_root = candidates[0]
    mapping: dict[str, dict[str, str]] = {}
    for source in source_paths:
        target = archive_root + source.removeprefix(active_root)
        source_blob = output(repo, "rev-parse", f"{head}:{source}") or ""
        target_blob = output(repo, "rev-parse", f"{accepted_head}:{target}") or ""
        if not source_blob or source_blob != target_blob:
            return {}
        mapping[source] = {"target": target, "blob": source_blob}
    return {"change": change, "archive_root": archive_root, "paths": mapping}


def _carrier_delta_paths(repo: Path, accepted_head: str, head: str) -> tuple[str, ...]:
    changed = output(repo, "diff", "--name-only", "--no-renames", "-z", accepted_head, head)
    return tuple(path for path in (changed or "").split("\0") if path)


def _archive_roots(repo: Path, accepted_head: str, change: str) -> tuple[str, ...]:
    archives = run_git(
        repo,
        "ls-tree",
        "-d",
        "--name-only",
        accepted_head,
        f"{OPEN_SPEC_ARCHIVE_ROOT}/",
        check=False,
    )
    return (
        tuple(
            path
            for path in archives.stdout.splitlines()
            if (parsed := parse_archived_change_root(path)) is not None and parsed[0] == change
        )
        if archives.returncode == 0
        else ()
    )


def admit_reviewed_content(root: Path, request: RetirementOperation) -> OpenFileBoundary | None:
    """Require no nontracked content, or the exact reviewed preimage no inspected process holds."""
    expected = request.reviewed_content
    if not expected:
        if os.path.lexists(request.worktree_path) and unreviewed_content(
            Path(request.worktree_path)
        ):
            refuse("retirement_content_review_required")
        return None
    observation = observe_open_files(
        root, tree=Path(request.worktree_path), index=Path(str(expected["index_path"]))
    )
    verify_reviewed_content(
        Path(request.worktree_path),
        expanded_content(root, expected),
        open_identities=observation.identities,
    )
    return observation.boundary


def admit_deletion(repo: Path, branch: str, head: str) -> None:
    """Ask the reference-transaction hook's deletion predicate before anything is removed.

    A receipt derived while the ref was unprotected must not take a worktree down for a deletion
    that the hook would refuse now. A detached path names no branch and has no ref to delete.
    """
    if branch and (gaps := prepared_deletion_gaps(repo, f"refs/heads/{branch}", head)):
        refuse(*gaps)


def control_root(worktrees: list[dict[str, object]], default: Path) -> Path | None:
    root = accepted_worktree_root(worktrees, default).resolve()
    observed = any(
        lane["role"] == ROLE_ACCEPTED_ROOT and Path(str(lane["path"])).resolve() == root
        for lane in worktrees
    )
    return root if observed and root.is_dir() else None


def lane(
    repo: Path,
    lane: dict[str, object],
    leases: dict[str, dict[str, object]],
    *,
    accepted_head: str,
    mode: Literal["landed", "superseded"],
    retained: bool = False,
) -> dict[str, object]:
    branch, path = str(lane["branch"]), Path(str(lane["path"]))
    head = str(lane["head"])
    lease = leases.get(branch, {})
    lease_state = str(lease.get("lease_state") or "missing")
    merged = is_ancestor(repo, head, accepted_head)
    gaps = [
        gap
        for failed, gap in (
            (mode == "landed" and not merged, "work_lane_not_merged"),
            (mode == "superseded" and merged, "work_lane_already_merged_use_retire_landed"),
            (has_changed_paths(path), "work_lane_dirty"),
        )
        if failed
    ]
    if lease_state == "unknown" or (
        mode == "superseded" and not retained and lease_state != "valid"
    ):
        gaps.append(
            {
                "unknown": f"work_lane_lease_unknown:{branch}",
                "expired": f"work_lane_lease_expired:{branch}",
            }.get(lease_state, f"work_lane_missing_lease:{branch}")
        )
    return {
        "branch": branch,
        "path": path.as_posix(),
        "head": head,
        "lease": retirement_lease(lease),
        "lease_state": lease_state,
        "retire_ready": not gaps,
        "required_gaps": gaps,
    }


def retirement_lease(lease: dict[str, object]) -> dict[str, object]:
    """Project a Lease for a retirement record: its generation and, where recorded, its binding."""
    generation = {key: value for key, value in lease_generation(lease).items() if key != "lane_ref"}
    binding = {"holder_binding": lease["holder_binding"]} if lease.get("holder_binding") else {}
    return generation | binding | {"mints_authority": False}


def holder_ref(lane: dict[str, object]) -> str:
    return str(cast("dict[str, object]", lane.get("lease") or {}).get("holder_ref") or "")


def holder_gaps(lane: dict[str, object]) -> list[str]:
    branch = str(lane.get("branch") or "")
    if not lane:
        # No lane was observed to retire, so there is no authority here to retire it.
        return ["foreign_work_lane_retire_authority_required"]
    if lane.get("lease_state") not in {"valid", "expired", "missing"}:
        # Only a Lease the store reports missing may skip the holder comparison. Any other state
        # this release does not recognise, an unknown observation included, is refused outright
        # rather than admitted on a comparison that never ran.
        return [f"work_lane_lease_unknown:{branch}"]
    actor = process_actor()
    if not actor:
        return [f"invocation_actor_missing:{branch}"]
    lease = cast("dict[str, object]", lane.get("lease") or {})
    if lane.get("lease_state") == "missing":
        # A missing Lease records no generation whose binding could be compared, so the caller
        # is held to the ref it declares and that ref to its own session (design D3). A record
        # that still names another holder stays that holder's: not this caller's retirement.
        holder = str(lease.get("holder_ref") or "")
        if holder and holder != actor:
            return ["foreign_work_lane_retire_authority_required"]
        return _missing_identity_gaps(actor, branch)
    identity_gaps = lease_holder_gaps(lease, branch=branch, actor=actor)
    # A label that names another holder is a foreign lane, its holder's to hand off; every other
    # identity gap keeps its own code, whose step is the rebind or the takeover.
    foreign = any(gap.startswith("lease_holder_mismatch:") for gap in identity_gaps)
    return ["foreign_work_lane_retire_authority_required"] if foreign else list(identity_gaps)


def _missing_identity_gaps(actor: str, branch: str) -> list[str]:
    # An identity this process cannot read is a refusal with its registered code, never an
    # exception at the boundary: the element it reads (the process table, a `/proc` entry) can
    # fail as an `OSError`, a runtime error, or a value the reader cannot parse.
    try:
        return list(self_identity_gaps(actor, branch))
    except OSError, RuntimeError, ValueError:
        return [f"lease_identity_unavailable:{branch}"]


def _refused_effect(error: OSError | ValueError) -> tuple[str, ...]:
    """Name every gap of a refusal whole; other errors can hold a path, so only their code."""
    if isinstance(error, OutcomeError):
        return refused_gaps(error)
    return (str(error).partition(":")[0],)


def effect_gaps(
    invocation_root: Path,
    control_root: Path,
    *,
    mode: Literal["landed", "superseded"],
    policy: BranchRolePolicy,
    lane: dict[str, object],
    authority_lane: dict[str, object],
    accepted_head: str,
) -> list[str]:
    gaps: list[str] = []
    if output(control_root, "symbolic-ref", "--short", "HEAD") != policy.accepted_branch:
        gaps.append("retirement_control_root_stale")
    current_accepted = output(control_root, "rev-parse", policy.accepted_branch) or ""
    if not gaps and current_accepted != accepted_head:
        gaps.append("accepted_ref_stale")
    if not gaps and authority_lane.get("branch") != lane.get("branch"):
        authority_path = Path(str(authority_lane.get("path") or ""))
        authority_branch = str(authority_lane.get("branch") or "")
        if (
            invocation_root.resolve() != authority_path.resolve()
            or output(invocation_root, "symbolic-ref", "--short", "HEAD") != authority_branch
        ):
            gaps.append("retirement_authority_checkout_stale")
        elif observed_gaps := reobservation_gaps(
            str(authority_lane.get("branch") or ""),
            str(authority_lane.get("path") or ""),
            str(authority_lane.get("head") or ""),
        ):
            gaps.extend(observed_gaps)
    if not gaps:
        gaps.extend(holder_gaps(authority_lane))
    if not gaps:
        gaps.extend(archive_absorption_gaps(control_root, lane, accepted_head))
    if not gaps:
        try:
            transaction_root, plan = linked_retirement_plan(
                control_root,
                lane,
                accepted=(policy.accepted_branch, accepted_head),
                authority=authority_lane,
                mode=mode,
                actor=process_actor(),
                worktree_clean=True,
            )
            admit_git_effect(transaction_root, plan)
        except (OSError, ValueError) as error:
            gaps.extend(_refused_effect(error))
    return gaps


def archive_absorption_gaps(
    control_root: Path, lane: dict[str, object], accepted_head: str
) -> list[str]:
    """Recheck the exact archived carrier mapping before retirement."""
    archive_absorption = cast("dict[str, object]", lane.get("archive_absorption") or {})
    if not archive_absorption:
        return []
    observed = archived_carrier_absorption(
        control_root,
        head=str(lane.get("head") or ""),
        accepted_head=accepted_head,
    )
    return [] if observed == archive_absorption else ["retirement_archive_absorption_stale"]


def reobservation_gaps(
    branch: str,
    path: str,
    expect_head: str,
) -> list[str]:
    gaps: list[str] = []
    lane_path = Path(path) if path else Path()
    if not path or not lane_path.is_dir():
        return [*gaps, "retirement_worktree_path_unavailable"]
    for args, gap, expected in (
        (("rev-parse", f"refs/heads/{branch}"), "retirement_ref", expect_head),
        (("symbolic-ref", "--short", "HEAD"), "retirement_worktree_branch", branch),
        (("rev-parse", "HEAD"), "retirement_worktree_head", expect_head),
        (("status", "--porcelain", "--untracked-files=all"), "retirement_worktree_status", ""),
    ):
        result = run_git(lane_path, *args, check=False)
        value = result.stdout.strip()
        if result.returncode != 0:
            gaps.append(f"{gap}_unavailable")
        elif expected and value != expected:
            gaps.append(f"{gap}_stale")
        elif gap == "retirement_worktree_status" and value:
            gaps.append("work_lane_dirty")
    return sorted(set(gaps))
