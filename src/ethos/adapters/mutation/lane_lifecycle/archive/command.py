"""Archive one completed OpenSpec Change through the common Git effect executor."""

import os
from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING
from typing import Any
from typing import NamedTuple

import ethos.adapters.mutation.lane_lifecycle.archive.effect as archive_effect
import ethos.adapters.openspec.cli as openspec_cli
from ethos.adapters.actor import process_actor
from ethos.adapters.admission.current.resolution import CurrentResolution
from ethos.adapters.admission.current.resolution import resolve_current_resolution
from ethos.adapters.holder_identity import identity_step
from ethos.adapters.mutation.lane_lifecycle.archive.compensation import compensate_archive
from ethos.adapters.mutation.lane_lifecycle.change_overlay import lifecycle_effect_outcome
from ethos.adapters.mutation.lane_lifecycle.change_overlay import lifecycle_report
from ethos.adapters.mutation.remediation.guidance import archive_recovery_command
from ethos.adapters.openspec.archive_projection import normalize_projected_specs
from ethos.adapters.openspec.archive_readiness import archive_readiness_gaps
from ethos.adapters.openspec.archive_readiness import complete_change
from ethos.adapters.openspec.lifecycle.archive_binding import collision_preservation_path
from ethos.adapters.openspec.lifecycle.archive_transition import archive_postimage
from ethos.adapters.repo.commit.admission import commit_subject_gap
from ethos.adapters.repo.dirty.change_provenance import changed_paths
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import git_stdout
from ethos.adapters.repo.git_effects import compensate_git_worktree
from ethos.adapters.repo.git_effects import move_tracked_tree
from ethos.adapters.repo.status.workspace import workspace_status_observation
from ethos.contracts.branch.roles import ROLE_WORK_LANE
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import os_error_gap
from ethos.contracts.outcome import refuse
from ethos.contracts.outcome import refused_gaps
from ethos.repository.openspec.identifiers import archived_change_root
from ethos.repository.policy.commit import load_commit_policy

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


class ArchiveCollision(NamedTuple):
    """One immutable archive collision and its preservation target."""

    path: str
    tree: str
    preserved_path: str


def archive_collision(root: Path, head: str, change: str) -> ArchiveCollision | None:
    """Describe the deterministic preservation target for today's collision."""
    path = archived_change_root(change, datetime.now(UTC).date())
    tree = git_stdout(root, "rev-parse", f"{head}:{path}")
    if not tree:
        return None
    preserved = collision_preservation_path(path, tree, head)
    if git_stdout(root, "rev-parse", f"{head}:{preserved}") or os.path.lexists(root / preserved):
        refuse("openspec_archive_collision_preservation_conflict")
    return ArchiveCollision(path, tree, preserved)


def _archive_failure_gaps(error: OSError | ValueError) -> list[str]:
    """Read a refusal's own gaps, and name an operating system failure by its errno.

    A refusal keeps every gap it carries. The archive graph still reports a few of its refusals
    as a plain `ValueError` whose message is the gap (relocation and the Git effect executor);
    reading it through `refused_gaps` keeps that one gap, and an unexpected `TypeError` or any
    other error class is not caught here at all, so a defect is never reported as recoverable
    residue.
    """
    if isinstance(error, OSError):
        return [os_error_gap("archive_operation_io_failed", error)]
    return list(refused_gaps(error))


def archive_change(
    *,
    root: Path,
    change: str,
    expect_head: str,
    subject: str | None = None,
    apply: bool = False,
    compensate: bool = False,
) -> dict[str, object]:
    """Run official OpenSpec archive, or its compensation, through one exact Git effect."""
    repo = root.resolve()
    status, authority = workspace_status_observation(repo, include_foreign_path_scope=False)
    head = str(status.get("head") or current_tracked_head(repo))
    branch = str(status.get("branch") or git_stdout(repo, "branch", "--show-current"))
    try:
        if compensate or head != expect_head:
            existing = (
                compensate_archive(
                    repo,
                    branch=branch,
                    head=head,
                    change=change,
                    expect_head=expect_head,
                    apply=apply,
                )
                if compensate
                else archive_effect.recover_archive_effect(
                    repo, branch=branch, head=head, change=change, apply=apply
                )
            )
            if existing is not None:
                return existing
        observed = archive_postimage(repo, head=head, change=change)
        resolution = resolve_current_resolution(
            repo,
            status=status,
            authority=authority,
            change=change,
            changed=False,
            intent_tree_ref=(head if observed is not None and observed.scope is not None else None),
        )
        staged = observed is not None and observed.scope is not None
        resolution_gaps = _archive_resolution_gaps(resolution, change, staged=staged)
        if resolution_gaps:
            return archive_preflight_report(
                branch,
                head,
                change,
                resolution_gaps,
                lease=resolution.lease,
                next_action=resolution.next_action or None,
                user_decision_required=resolution.user_decision_required,
                root=repo,
                actor=process_actor(),
            )
        gaps = _archive_coordinate_gaps(str(status.get("role") or ""), head, expect_head)
        if gaps:
            return archive_preflight_report(
                branch, head, change, gaps, lease=resolution.lease, root=repo, actor=process_actor()
            )
        commit_subject, subject_gap = _archive_commit_subject(repo, change, subject)
        if subject_gap:
            return archive_preflight_report(
                branch,
                head,
                change,
                [subject_gap],
                lease=resolution.lease,
                next_action=archive_recovery_command(
                    change,
                    head,
                    subject="<repository-policy-compliant-subject>",
                ),
                user_decision_required=True,
                root=repo,
                actor=process_actor(),
            )
        if staged:
            result = _finalize_existing_archive(
                repo,
                branch,
                head,
                change,
                dict(observed.scope),
                subject=commit_subject,
                apply=apply,
                resolution=resolution,
            )
        else:
            result = _archive_active_change(
                repo,
                branch,
                head,
                change,
                active_present=observed.active_present if observed is not None else False,
                subject=commit_subject,
                apply=apply,
                resolution=resolution,
            )
    except (ValueError, OSError) as error:
        current = current_tracked_head(repo)
        return lifecycle_report(
            branch,
            current,
            "repair_required",
            _archive_failure_gaps(error),
            change=change,
            **lifecycle_effect_outcome(
                kind="committed_residue" if current != expect_head else "zero_effect",
                next_action=archive_recovery_command(
                    change, expect_head, subject=subject, compensate=compensate
                ),
            ),
        )
    else:
        return result


def _archive_commit_subject(root: Path, change: str, explicit: str | None) -> tuple[str, str]:
    """Select one explicit or semantic-default subject through tracked policy."""
    default = f"chore(openspec): archive {change}"
    policy = load_commit_policy(root)
    selected = explicit if explicit is not None else default
    if not (gap := commit_subject_gap(policy, selected)):
        return selected, ""
    if explicit is None:
        return "", "archive_commit_subject_required"
    return "", gap


def _archive_resolution_gaps(
    resolution: CurrentResolution,
    change: str,
    *,
    staged: bool,
) -> list[str]:
    """Return the authority gaps relevant to the observed archive phase."""
    if not staged:
        return _archive_readiness(resolution, change)
    gaps = list(resolution.required_gaps)
    if resolution.commitment is None and not gaps:
        gaps.append(f"commitment_invalid:{change}")
    return gaps


def _archive_active_change(
    repo: Path,
    branch: str,
    head: str,
    change: str,
    *,
    active_present: bool,
    subject: str,
    apply: bool,
    resolution: CurrentResolution,
) -> dict[str, object]:
    gaps = (
        ["openspec_archive_delta_invalid"]
        if not active_present
        else ["work_lane_dirty"]
        if git_stdout(repo, "status", "--short")
        else _archive_readiness(resolution, change)
    )
    collision = None
    if not gaps:
        try:
            collision = archive_collision(repo, head, change)
        except OutcomeError as error:
            gaps = list(refused_gaps(error))
    if not gaps and not apply and resolution.authority is not None:
        # A preview simulates the merge as the proof does; an apply keeps the native diagnostics.
        tree = resolution.authority.current_tree
        gaps = list(archive_readiness_gaps(repo, change=change, tree=tree))
    if gaps or not apply:
        return lifecycle_report(
            branch,
            head,
            "blocked" if gaps else "ready_to_archive",
            gaps,
            change=change,
            **lifecycle_effect_outcome(
                kind="zero_effect",
                next_action=(
                    "ethos lane status --json"
                    if gaps
                    else archive_recovery_command(change, head, subject=subject)
                ),
                user_decision_required=bool(gaps),
            ),
            **({"archive_collision": collision._asdict()} if collision else {}),
        )
    try:
        return _apply_archive(
            repo,
            branch,
            head,
            change,
            subject=subject,
            resolution=resolution,
            collision=collision,
        )
    except (ValueError, OSError) as error:
        if current_tracked_head(repo) != head:
            return lifecycle_report(
                branch,
                current_tracked_head(repo),
                "repair_required",
                _archive_failure_gaps(error),
                change=change,
                **lifecycle_effect_outcome(
                    kind="committed_residue",
                    next_action=archive_recovery_command(change, head, subject=subject),
                ),
                **({"archive_collision": collision._asdict()} if collision else {}),
            )

        def compensate() -> None:
            compensate_git_worktree(
                repo,
                head=head,
                untracked_path=collision.preserved_path if collision else "",
            )

        return archive_failure_report(
            branch,
            head,
            change,
            _archive_failure_gaps(error),
            compensate=compensate,
            subject=subject,
            **({"archive_collision": collision._asdict()} if collision else {}),
        )


def _archive_coordinate_gaps(role: str, head: str, expect_head: str) -> list[str]:
    """Archive needs the exact Work Lane head; its proof follows the archive."""
    if role != ROLE_WORK_LANE:
        return ["archive_requires_work_lane"]
    return [] if head == expect_head else ["expect_head_mismatch"]


def _finalize_existing_archive(
    repo: Path,
    branch: str,
    head: str,
    change: str,
    postimage: dict[str, Any],
    *,
    subject: str,
    apply: bool,
    resolution: CurrentResolution,
) -> dict[str, object]:
    if apply:
        return archive_effect.commit_archive_postimage(
            repo,
            branch,
            change,
            head,
            postimage,
            commitment=resolution.commitment,
            lease=resolution.lease,
            owned_mutation=False,
            compensation_path=str(postimage["archive_path"]),
            subject=subject,
        )
    return lifecycle_report(
        branch,
        head,
        "ready_to_finalize_archive",
        [],
        change=change,
        archive_path=postimage["archive_path"],
        changed_paths=postimage["changed_paths"],
        **lifecycle_effect_outcome(
            kind="zero_effect",
            next_action=archive_recovery_command(change, head, subject=subject),
        ),
    )


def _archive_readiness(resolution: CurrentResolution, change: str) -> list[str]:
    gaps = list(resolution.required_gaps)
    if resolution.commitment is None and not gaps:
        gaps.append(f"commitment_invalid:{change}")
    observed = isinstance(resolution.openspec.get("lifecycle"), dict)
    if (observed or not gaps) and complete_change(resolution.openspec) != change:
        gaps.append(f"openspec_change_incomplete:{change}")
    return list(dict.fromkeys(gaps))


def _apply_archive(
    repo: Path,
    branch: str,
    head: str,
    change: str,
    *,
    subject: str,
    resolution: CurrentResolution,
    collision: ArchiveCollision | None = None,
) -> dict[str, object]:
    command = openspec_cli.openspec_base_command()
    if command is None:
        return lifecycle_report(
            branch,
            head,
            "blocked",
            ["openspec_official_cli_missing"],
            change=change,
            **lifecycle_effect_outcome(
                kind="zero_effect",
                next_action="ethos lane status --json",
                user_decision_required=True,
            ),
        )
    if collision is not None:
        move_tracked_tree(repo, collision.path, collision.preserved_path)
    archive_command = openspec_cli.archive_command(repo, change)
    result = openspec_cli.run_json(repo, command, archive_command[1:])
    mutation_gaps, archive_path = openspec_cli.archive_result(repo, change, result)
    compensation_path = collision.preserved_path if collision else archive_path

    def compensate() -> None:
        compensate_git_worktree(repo, head=head, untracked_path=compensation_path)

    if mutation_gaps:
        return archive_failure_report(
            branch,
            head,
            change,
            mutation_gaps,
            compensate=compensate,
            subject=subject,
            command=result.get("command", []),
            **({"archive_collision": collision._asdict()} if collision else {}),
        )
    try:
        normalize_projected_specs(repo, paths=changed_paths(repo))
        observed = archive_postimage(repo, head=head, change=change)
    except (ValueError, OSError) as error:
        return archive_failure_report(
            branch,
            head,
            change,
            _archive_failure_gaps(error),
            compensate=compensate,
            subject=subject,
        )
    if observed is None or observed.active_present or observed.scope is None:
        return archive_failure_report(
            branch,
            head,
            change,
            ["openspec_archive_delta_invalid"],
            compensate=compensate,
            subject=subject,
        )
    return archive_effect.commit_archive_postimage(
        repo,
        branch,
        change,
        head,
        dict(observed.scope),
        commitment=resolution.commitment,
        lease=resolution.lease,
        owned_mutation=True,
        compensation_path=compensation_path,
        subject=subject,
        result=result,
    )


# The holder gaps every lane write shares, by the archive state each projects.
_IDENTITY_STATES = {
    "lease_holder_mismatch": "different_holder",
    "lease_binding_mismatch": "different_holder",
    "lease_binding_missing": "lease_unbound",
    "lease_binding_unreadable": "binding_unreadable",
}


def archive_preflight_report(
    branch: str,
    head: str,
    change: str,
    gaps: list[str],
    *,
    lease: dict[str, object] | None = None,
    next_action: str | None = None,
    user_decision_required: bool | None = None,
    root: Path,
    actor: str,
) -> dict[str, object]:
    """Project the first exact coordinate failure before any archive effect.

    The root and the actor are required: an identity state names its own step only when the
    caller is known, and a caller that omits them would publish a step nobody can run.
    """
    first = gaps[0]
    state = {
        f"work_lane_missing_lease:{branch}": "lease_missing",
        f"work_lane_lease_expired:{branch}": "lease_expired",
    }.get(first) or _IDENTITY_STATES.get(first.partition(":")[0], "blocked")
    generation = lease or {}
    resolved_action = next_action or "ethos lane status --json"
    decision_required = (
        state in {"lease_missing", "different_holder", "lease_unbound", "binding_unreadable"}
        if user_decision_required is None
        else user_decision_required
    )
    if next_action is None and state in {
        "lease_unbound",
        "different_holder",
        "binding_unreadable",
    }:
        # Every different-holder case, a crossed label and another session's binding alike, is
        # the one step `identity_step` owns: this surface hand-writes neither a handoff nor a
        # takeover, so the same gap reads the same way wherever it is refused.
        resolved_action = (
            identity_step((first,), root=root, branch=branch, lease=generation, actor=actor)
            or resolved_action
        )
    elif next_action is None and state == "lease_expired":
        resolved_action = (
            "ethos lane lease resume "
            f"--generation {generation.get('generation', '')} "
            f"--expires-at {generation.get('expires_at', '')} "
            f"--branch {branch} "
            f"--holder-ref {generation.get('holder_ref', '')} "
            "--apply --json"
        )
    return lifecycle_report(
        branch,
        head,
        state,
        gaps,
        change=change,
        **lifecycle_effect_outcome(
            kind="zero_effect",
            next_action=resolved_action,
            user_decision_required=decision_required,
        ),
    )


def archive_failure_report(
    branch: str,
    head: str,
    change: str,
    gaps: list[str],
    *,
    compensate: Callable[[], None],
    subject: str | None = None,
    **details: object,
) -> dict[str, object]:
    """Report exact pre-CAS compensation without inventing recovery state."""
    try:
        compensate()
    except (OSError, ValueError) as error:
        return lifecycle_report(
            branch,
            head,
            "repair_required",
            [*gaps, "openspec_archive_compensation_failed"],
            change=change,
            **lifecycle_effect_outcome(
                kind="compensation_failed",
                next_action="ethos lane status --json",
                user_decision_required=True,
            ),
            compensation_error=str(error),
            **details,
        )
    return lifecycle_report(
        branch,
        head,
        "blocked",
        gaps,
        change=change,
        **lifecycle_effect_outcome(
            kind="mutation_compensated",
            next_action=archive_recovery_command(change, head, subject=subject),
        ),
        **details,
    )
