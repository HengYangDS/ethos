"""Start one owned Work Lane from the exact candidate object."""

import os
import re
import shlex
from datetime import UTC
from datetime import date
from datetime import datetime
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.holder_identity import holder_gaps
from ethos.adapters.holder_identity import identity_step
from ethos.adapters.holder_identity import minted_binding
from ethos.adapters.holder_identity import self_identity_gaps
from ethos.adapters.repo.commit.admission import commit_policy_for_revision
from ethos.adapters.repo.commit.admission import commit_policy_report
from ethos.adapters.repo.dirty.change_provenance import changed_paths
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.hook.activation import install_hook_launchers
from ethos.adapters.repo.runtime.materialization.input_resolution import (
    require_runtime_wheel_provenance,
)
from ethos.adapters.repo.runtime.selection import runtime_command
from ethos.adapters.repo.status.workspace import workspace_status
from ethos.adapters.repo.trust_anchor.verification import verify_commit_trust
from ethos.adapters.repo.worktree_effects import add_worktree
from ethos.adapters.repo.worktree_effects import remove_worktree
from ethos.adapters.repo.worktree_list import listed_worktrees
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_lease
from ethos.adapters.store.state.lease.projection import LeaseObservation
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.branch.roles import ROLE_ACCEPTED_ROOT
from ethos.contracts.branch.roles import BranchRolePolicy
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.coordination import HolderRef
from ethos.contracts.coordination import LaneLease
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.outcome import outcome_of
from ethos.contracts.outcome import refusal
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from ethos.normalization.coercion import integer_value

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ethos.contracts.semantic import Attestation


def _slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name.strip().lower()).strip("-") or "work"


def _undated_slug(slug: str) -> str:
    """Return a slug without its leading `yyyymmdd-` calendar date, or "" without one."""
    prefix, separator, rest = slug.partition("-")
    if not (separator and rest and len(prefix) == 8 and prefix.isdigit()):
        return ""
    try:
        date.fromisoformat(prefix)
    except ValueError:
        return ""
    return rest


def default_worktree_path(repo: Path, branch: str) -> Path:
    """Return the default sibling worktree path for one role branch."""
    return repo.with_name(f"{repo.name}-{_slug(branch)}")


def _target(
    repo: Path,
    policy: BranchRolePolicy,
    *,
    name: str,
    path: Path | None,
    observed_at: datetime,
) -> tuple[str, Path, dict[str, object] | None]:
    """Place every Work Lane at `<repository>-worktrees/<yyyymmdd>-<slug>/`."""
    slug = _slug(name)
    lane_id = f"{observed_at.astimezone(UTC):%Y%m%d}-{slug}"
    branch = policy.work_branch(lane_id)
    # The canonical checkout owns the Git common directory, so a lane started from an
    # accepted sibling worktree still joins the repository's one lane family.
    common = Path(git_common_dir(repo))
    family = common.parent if common.name == ".git" else repo
    target = (family.parent / f"{family.name}-worktrees" / lane_id).resolve()
    if undated := _undated_slug(slug):
        # Lane start supplies the date, so a dated name would repeat it in the path.
        return (
            branch,
            target,
            _blocked(branch, target, "work_lane_name_dated", undated_name=undated),
        )
    if path is not None and path.resolve() != target:
        return (
            branch,
            target,
            _blocked(
                branch,
                target,
                "work_lane_path_not_canonical",
                supplied_path=path.resolve().as_posix(),
            ),
        )
    return branch, target, None


def _target_action(repo: Path, holder_ref: str, block: Mapping[str, object]) -> str:
    """Name the start of the undated slug for a dated name, otherwise repository status."""
    root = shlex.quote(repo.as_posix())
    if undated := block.get("undated_name"):
        return (
            f"ethos lane start {shlex.quote(str(undated))} "
            f"--holder-ref {shlex.quote(holder_ref)} --root {root} --json"
        )
    return f"ethos status --root {root} --json"


def _candidate_gap(repo: Path, candidate: dict[str, object]) -> tuple[str, dict[str, object]]:
    if not candidate["exists"]:
        return "candidate_branch_missing", {}
    if not candidate["worktree_exists"]:
        return "candidate_worktree_missing", {}
    candidate_path = Path(str(candidate["worktree_path"]))
    branch = str(candidate["branch"])
    head = str(candidate["head"])
    checks = (
        ("candidate_worktree_dirty", bool(changed_paths(candidate_path))),
        ("candidate_head_changed_during_lane_start", ref_head(repo, branch) != head),
        (
            "candidate_worktree_head_changed_during_lane_start",
            run_git(candidate_path, "rev-parse", "HEAD", check=False).stdout.strip() != head,
        ),
    )
    if gap := next((name for name, failed in checks if failed), ""):
        return gap, {}
    return "", {}


def _admit(
    repo: Path, *, branch: str, target: Path, base: str | None = None
) -> tuple[dict[str, object], dict[str, object] | None]:
    status = workspace_status(repo)
    if status["role"] != ROLE_ACCEPTED_ROOT or status["dirty"]:
        return {}, _blocked(
            branch,
            target,
            "lane_start_requires_clean_accepted_root",
            role=status["role"],
            dirty=status["dirty"],
        )
    candidate = cast("dict[str, object]", status["candidate"])
    gap, details = _candidate_gap(repo, candidate)
    if gap:
        return {}, _blocked(branch, target, gap, **details)
    head = str(candidate["head"]) if base is None else base
    current_ref = ref_head(repo, branch)
    if current_ref and current_ref != head:
        return {}, _blocked(branch, target, "lane_start_target_ref_exists")
    if os.path.lexists(target):
        expected = {"worktree": str(target), "HEAD": head, "branch": f"refs/heads/{branch}"}
        if not any(expected.items() <= item.items() for item in listed_worktrees(repo) or ()):
            return {}, _blocked(branch, target, "lane_start_target_path_exists")
    return candidate, None


def _require_base(repo: Path, base: str | None) -> None:
    """Admit one exact native commit through today's trust inputs, never historical policy."""
    if base is None:
        return
    if (
        not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", base)
        or run_git(repo, "rev-parse", "--verify", f"{base}^{{commit}}", check=False).stdout.strip()
        != base
    ):
        message = "lane_start_base_commit_invalid"
        raise ValueError(message)
    policy = commit_policy_for_revision(repo, current_tracked_head(repo))
    admission = commit_policy_report(repo, policy, base, verify_trust=False)
    if admission["required_gaps"]:
        message = ";".join(cast("list[str]", admission["required_gaps"]))
        raise ValueError(message)
    trust = verify_commit_trust(repo, base)
    if trust["verdict"] != "pass":
        message = ";".join(cast("list[str]", trust["required_gaps"]))
        raise ValueError(message or "lane_start_base_commit_untrusted")


def _identity_gaps(branch: str, holder_ref: str, observation: LeaseObservation) -> tuple[str, ...]:
    """Return the gaps that keep the caller from starting or re-entering the lane as the ref.

    The ref must name this process whatever the Lease's state. A Lease in state valid or expired
    is then decided by its holder (design D3), and a missing one records no binding to compare,
    so the caller is held to the ref it declares; an expired Lease also names its own state, so
    the caller reads why the lane cannot be entered rather than only who it belongs to.
    """
    gaps = list(self_identity_gaps(holder_ref, branch))
    if observation.state in {"valid", "expired"}:
        gaps.extend(holder_gaps(observation.record(), branch=branch, actor=holder_ref))
    if observation.state == "expired":
        gaps.append(f"work_lane_lease_expired:{branch}")
    return tuple(dict.fromkeys(gaps))


def _lease(repo: Path, branch: str, holder_ref: str) -> tuple[dict[str, object], bool]:
    # One observation decides both who may enter and whether a Lease is minted.
    observation = observe_lease(state_database(repo), branch)
    if identity_gaps := _identity_gaps(branch, holder_ref, observation):
        raise refusal(*identity_gaps)
    if observation.state != "missing":
        record = observation.record()
        if observation.state != "valid":
            msg = f"work_lane_lease_{observation.state}:{branch}"
            raise ValueError(msg)
        return record, False
    now = datetime.now(UTC)
    return (
        acquire_lease(
            state_database(repo),
            lease=LaneLease(
                lane_ref=branch,
                holder_ref=HolderRef.parse(holder_ref),
                generation=1,
                expires_at=now + timedelta(days=1),
                holder_binding=minted_binding(),
            ),
        ),
        True,
    )


def _rollback_start(
    repo: Path,
    *,
    policy: BranchRolePolicy,
    branch: str,
    target: Path,
    head: str,
    candidate_head: str,
    holder_ref: str,
    lease: dict[str, object] | None,
    ref_created: bool,
    worktree_created: bool | None,
) -> list[str]:
    """Compensate proved creations; retain unknown projections and their dependencies."""
    gaps: list[str] = []
    if worktree_created is None and os.path.lexists(target):
        return ["lane_start_worktree_cleanup_failed"]
    if worktree_created:
        try:
            remove_worktree(repo, target, branch=branch, head=head, force=False)
        except OSError, ValueError:
            return ["lane_start_worktree_cleanup_failed"]
    if lease is not None:
        try:
            revoke_lease(
                state_database(repo),
                request=LeaseOperationRequest(
                    operation="revoke",
                    branch=branch,
                    holder_ref=holder_ref,
                    generation=integer_value(lease["generation"]),
                    expires_at=str(lease["expires_at"]),
                    apply=True,
                ),
            )
        except OSError, ValueError:
            return ["lane_start_lease_cleanup_failed"]
    if ref_created:
        try:
            _delete_started_ref(
                repo,
                policy=policy,
                branch=branch,
                head=head,
                candidate_head=candidate_head,
                holder_ref=holder_ref,
            )
        except OSError, ValueError:
            gaps.append("lane_start_ref_cleanup_failed")
    return gaps


def _start_effect(
    policy: BranchRolePolicy, branch: str, head: str, candidate_head: str
) -> GitEffect:
    return GitEffect(
        updates={f"refs/heads/{branch}": GitRefUpdate(expected="0" * len(head), desired=head)},
        assertions={f"refs/heads/{policy.candidate_branch}": candidate_head},
    )


def _create_ref(
    repo: Path,
    *,
    policy: BranchRolePolicy,
    branch: str,
    head: str,
    candidate_head: str,
    holder_ref: str,
) -> Attestation:
    effect = _start_effect(policy, branch, head, candidate_head)
    plan = compile_observed_git_effect(
        repo,
        None,
        effect,
        head=current_tracked_head(repo),
        prior_attestations={},
        policy={
            "operation": "lane.start",
            "subject": branch,
            "holder_ref": holder_ref,
            "candidate_branch": policy.candidate_branch,
        },
    )
    return execute_git_effect(repo, plan, issuer=holder_ref)


def _delete_started_ref(
    repo: Path,
    *,
    policy: BranchRolePolicy,
    branch: str,
    head: str,
    candidate_head: str,
    holder_ref: str,
) -> None:
    effect = _start_effect(policy, branch, head, candidate_head).inverse()
    plan = compile_observed_git_effect(
        repo,
        None,
        effect,
        head=head,
        prior_attestations={},
        policy={
            "operation": "lane.start.compensate",
            "subject": branch,
            "holder_ref": holder_ref,
            "candidate_branch": policy.candidate_branch,
        },
    )
    execute_git_effect(repo, plan, issuer=holder_ref)


def _runner_bootstrap(repo: Path, target: Path) -> dict[str, str]:
    resolved = target.resolve().as_posix()
    command = runtime_command(repo)
    return {
        "command": command,
        "environment_scope": "git_common_package_runtime",
        "next_action": (f"{command} status --root {shlex.quote(resolved)} --json"),
    }


def start_work_lane(
    *,
    root: Path,
    name: str,
    path: Path | None = None,
    holder_ref: str,
    base: str | None = None,
    apply: bool = False,
) -> dict[str, object]:
    """Create or resume one exact Work Lane under current candidate and trust authority."""
    repo = repository_root(root)
    policy = load_branch_role_policy(repo)
    branch, target, target_block = _target(
        repo,
        policy,
        name=name,
        path=path,
        observed_at=datetime.now(UTC),
    )
    if target_block is not None:
        return target_block | {"next_action": _target_action(repo, holder_ref, target_block)}
    try:
        holder_ref = HolderRef.parse(holder_ref).serialize()
    except ValueError:
        return _blocked(branch, target, "holder_ref_invalid") | {
            "next_action": "ethos lane start --help",
            "user_decision_required": True,
        }
    candidate, admission_block = _admit(repo, branch=branch, target=target, base=base)
    bootstrap: dict[str, str] = {}
    candidate_head = str(candidate.get("head") or "")
    head = candidate_head if base is None else base
    if admission_block is None:
        try:
            bootstrap = _runner_bootstrap(repo, target)
            if not apply:
                _require_base(repo, base)
        except ValueError as error:
            admission_block = _blocked(
                branch,
                target,
                *outcome_of(error, fallback="hook_runtime_current_invalid").gaps,
            )
    # Who may start or re-enter the lane is decided before the preview and before any effect.
    status_action = f"ethos status --root {shlex.quote(repo.as_posix())} --json"
    if admission_block is None:
        observed = observe_lease(state_database(repo), branch)
        if identity_gaps := _identity_gaps(branch, holder_ref, observed):
            # An identity refusal names its own recovery, as merge and archive do; the status
            # command below only stands for a refusal that names none.
            admission_block = _blocked(branch, target, *identity_gaps) | {
                "next_action": identity_step(
                    identity_gaps,
                    root=repo,
                    branch=branch,
                    lease=observed.record(),
                    actor=holder_ref,
                )
            }
    if admission_block is not None:
        return admission_block | {
            "next_action": admission_block.get("next_action") or status_action
        }
    base_option = f"--base {head} " if base is not None else ""
    apply_action = (
        f"ethos lane start {shlex.quote(name)} --path {shlex.quote(target.as_posix())} "
        f"--holder-ref {shlex.quote(holder_ref)} {base_option}--apply "
        f"--root {shlex.quote(repo.as_posix())} --json"
    )
    if not apply:
        return {
            "verdict": "pass",
            "state": "planned",
            "branch": branch,
            "base": policy.candidate_branch if base is None else head,
            "base_head": head,
            "head": head,
            "path": target.as_posix(),
            "runner_bootstrap": bootstrap,
            "required_gaps": [],
            "next_action": apply_action,
        }
    lease: dict[str, object] | None = None
    lease_created = False
    ref_created = False
    worktree_created = False if os.path.lexists(target) else None
    try:
        require_runtime_wheel_provenance()
        _require_base(repo, base)
        if ref_head(repo, branch) == head:
            ref_attestation = None
        else:
            ref_attestation = _create_ref(
                repo,
                policy=policy,
                branch=branch,
                head=head,
                candidate_head=candidate_head,
                holder_ref=holder_ref,
            )
            ref_created = True
        lease, lease_created = _lease(repo, branch, holder_ref)
        worktree_attestation = add_worktree(repo, target, branch=branch, head=head)
        worktree_created = (
            cast("Mapping[str, object]", worktree_attestation.payload.body["result"])["state"]
            == "applied"
        )
        hook_runtime = install_hook_launchers(target)
    except (OSError, RuntimeError, ValueError) as error:
        cleanup_gaps = _rollback_start(
            repo,
            policy=policy,
            branch=branch,
            target=target,
            head=head,
            candidate_head=candidate_head,
            holder_ref=holder_ref,
            lease=lease if lease_created else None,
            ref_created=ref_created,
            worktree_created=worktree_created,
        )
        gaps = outcome_of(error, fallback="lane_start_failed").gaps
        observed = observe_lease(state_database(repo), branch)
        # A refused apply must not name itself as its own recovery: an identity refusal names the
        # step that can succeed, and only a failure with no such step replays the apply.
        step = identity_step(
            gaps, root=repo, branch=branch, lease=observed.record(), actor=holder_ref
        )
        return _blocked(
            branch,
            target,
            *gaps,
            *cleanup_gaps,
            head=head,
            ref_state="present" if ref_head(repo, branch) == head else "absent",
            lease_state=observed.state,
            next_action=step or apply_action,
        )
    return {
        "verdict": "pass",
        "state": "started",
        "branch": branch,
        "base": policy.candidate_branch if base is None else head,
        "base_head": head,
        "head": head,
        "path": target.as_posix(),
        "holder_ref": holder_ref,
        "lease": lease,
        "ref_attestation": ref_attestation.model_dump(mode="json") if ref_attestation else {},
        "worktree_attestation": worktree_attestation.model_dump(mode="json"),
        "hook_runtime": hook_runtime,
        "runner_bootstrap": bootstrap,
        "required_gaps": [],
        "next_action": bootstrap["next_action"],
    }


def _blocked(branch: str, target: Path, *gaps: str, **details: object) -> dict[str, object]:
    return {
        "verdict": "block",
        "state": "blocked",
        "branch": branch,
        "path": target.as_posix(),
        **details,
        "required_gaps": list(gaps),
    }
