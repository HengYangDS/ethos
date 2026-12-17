"""Exact missing-to-owned coordination without retained-content mutation."""

import shlex
import sqlite3
import subprocess
from dataclasses import asdict
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from pathlib import Path

from ethos.adapters.holder_identity import declared_identity
from ethos.adapters.holder_identity import holder_identity
from ethos.adapters.holder_identity import identity_gaps_of
from ethos.adapters.holder_identity import identity_step
from ethos.adapters.holder_identity import minted_binding
from ethos.adapters.holder_identity import self_identity_gaps
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import identity_unreadable_diagnostic
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_refusal
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_unavailable_diagnostic
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.repo.dirty.change_provenance import dirty_content_sha256
from ethos.adapters.repo.dirty.change_provenance import index_content_sha256
from ethos.adapters.repo.git import committed_file_text
from ethos.adapters.repo.git import current_branch
from ethos.adapters.repo.git import current_head
from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.native_effect_attestation import NativeEffect
from ethos.adapters.repo.native_effect_attestation import issue_native_effect
from ethos.adapters.repo.profile import historical_repository_identity
from ethos.adapters.repo.status.workspace import worktree_records
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_or_recognize_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import recognition_gap
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.adapters.store.state.schema import state_database
from ethos.contracts.branch.roles import ROLE_WORK_LANE
from ethos.contracts.branch.roles import BranchRolePolicy
from ethos.contracts.branch.roles import strict_branch_role_policy_from_release_text
from ethos.contracts.coordination import HolderRef
from ethos.contracts.coordination import LaneLease
from ethos.contracts.outcome import refusal
from ethos.contracts.outcome import refuse
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.outcome import require
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.semantic import canonical_json_digest


def _require_reacquire(*, condition: bool, gap: str) -> None:
    """Refuse one reacquire precondition under the registered gap that names it."""
    require(condition, gap)


def _reacquire_expiry(expires_at: str, now: datetime) -> datetime:
    """Read the one expiry an apply may name, or refuse under its registered gap."""
    if not expires_at:
        return now + timedelta(days=1)
    try:
        expiry = datetime.fromisoformat(expires_at)
    except ValueError as error:
        refuse("lease_reacquire_expiry_invalid", cause=error)
    if expiry.utcoffset() is None:
        refuse("lease_reacquire_expiry_invalid")
    return expiry


def _reacquire_coordinates(root: Path, path: Path) -> dict[str, str]:
    repo, target = repository_root(root), path.resolve()
    records = worktree_records(repo, current_path=repo, policy=BranchRolePolicy())
    controls = []
    for row in records:
        try:
            declared = run_git(
                repo,
                "ls-tree",
                "--name-only",
                row["head"],
                "--",
                binding_path("release"),
                observation=True,
            ).stdout
            policy = (
                strict_branch_role_policy_from_release_text(
                    committed_file_text(repo, row["head"], binding_path("release"))
                )
                if declared
                else BranchRolePolicy()
            )
        except ValueError as error:
            # An unreadable release binding leaves this candidate's control status unknown: it may
            # be the accepted control, so uniqueness cannot be established without it. A candidate
            # silently dropped here would let another root pass as the only control.
            refuse("lease_reacquire_control_root_unreadable", cause=error)
        if row["branch"] == policy.accepted_branch:
            controls.append((Path(row["path"]).resolve(), row["head"], policy))
    _require_reacquire(
        condition=len(controls) == 1,
        gap="lease_reacquire_control_root_unavailable",
    )
    control, control_head, policy = controls[0]
    records = worktree_records(control, current_path=control, policy=policy)
    matching = [row for row in records if Path(row["path"]).resolve() == target]
    _require_reacquire(
        condition=len(matching) == 1 and target.is_dir(), gap="lease_reacquire_worktree_not_linked"
    )
    lane = matching[0]
    _require_reacquire(
        condition=lane["role"] == ROLE_WORK_LANE, gap="lease_reacquire_work_lane_required"
    )
    _require_reacquire(condition=lane["locked"] == "false", gap="lease_reacquire_worktree_locked")
    _require_reacquire(
        condition=git_common_dir(target) == git_common_dir(control),
        gap="lease_reacquire_common_directory_mismatch",
    )
    _require_reacquire(
        condition=current_branch(target) == lane["branch"], gap="lease_reacquire_branch_drift"
    )
    return {
        "control_root": control.as_posix(),
        "control_head": current_head(control),
        "policy_digest": canonical_json_digest(asdict(policy)),
        "repository": historical_repository_identity(control, tree_ref=control_head),
        "common_directory": git_common_dir(control),
        "path": target.as_posix(),
        "branch": lane["branch"],
        "head": current_head(target),
        "tree": current_tree(target),
        "index_sha256": index_content_sha256(target),
        "dirty_content_sha256": dirty_content_sha256(target),
    }


def reacquire_lease(
    *,
    root: Path,
    path: Path,
    holder_ref: str,
    expect_head: str = "",
    expect_snapshot: str = "",
    expires_at: str = "",
    authorize: bool = False,
    apply: bool = False,
) -> dict[str, object]:
    """Acquire missing coordination without replacing any retained Git content."""
    lease: dict[str, object] = {}
    coordinates: dict[str, str] = {}
    existing: dict[str, object] = {}
    derive_command = (
        "ethos",
        "lane",
        "lease",
        "reacquire",
        "--path",
        str(path),
        "--holder-ref",
        holder_ref,
        "--root",
        str(root),
        "--json",
    )
    continuation = shlex.join(derive_command)
    committed = False
    # Set once the write transaction is entered: a store refusal after that point is one whose
    # transaction rolled back, while a refusal before it wrote nothing at all.
    wrote = False
    try:
        holder = HolderRef.parse(holder_ref)
        coordinates = _reacquire_coordinates(root, path)
        identity_gaps = self_identity_gaps(holder.serialize(), coordinates["branch"])
        require(not identity_gaps, *identity_gaps)
        now = datetime.now(UTC)
        # The snapshot freezes the four coordinates, never the binding: the binding is a fact
        # about the applying process, so a preview and the apply it names cannot share one.
        expected_lease = LaneLease(
            lane_ref=coordinates["branch"],
            holder_ref=holder,
            generation=1,
            expires_at=_reacquire_expiry(expires_at, now),
        )
        _require_reacquire(
            condition=(not apply or bool(expires_at))
            and now < expected_lease.expires_at <= now + timedelta(days=1),
            gap="lease_reacquire_expiry_invalid",
        )
        snapshot = canonical_json_digest(
            {"coordinates": coordinates, "lease": expected_lease.to_payload()}
        )

        def recheck() -> None:
            _require_reacquire(
                condition=coordinates == _reacquire_coordinates(root, path)
                and not self_identity_gaps(holder.serialize(), coordinates["branch"]),
                gap="lease_reacquire_snapshot_drift",
            )

        recheck()
        database = state_database(Path(coordinates["control_root"]))
        observed = observe_lease(database, coordinates["branch"])
        existing = observed.record()
        try:
            # One read of the process table answers both questions: which binding this mint can
            # record, and whether it is the declared basis. Two reads could disagree, and a
            # disagreement would recognise a generation the caller cannot prove.
            identity = holder_identity()
        except (OSError, ValueError) as error:
            # A caller whose identity cannot be read or validated is a refusal with its
            # registered gap and diagnostic, never the raw error at the command boundary.
            return _refusal(
                refusal(f"lease_identity_unavailable:{coordinates['branch']}"),
                root=root,
                path=path,
                coordinates=coordinates,
                existing=existing,
                lease=lease,
                committed=committed,
                continuation=continuation,
                holder_ref=holder_ref,
                diagnostics=[identity_unreadable_diagnostic(error)],
            )
        binding = minted_binding(identity=identity)
        minted = expected_lease.model_copy(update={"holder_binding": binding})
        # A mint that binds nothing is either the declared basis or a read that failed; only the
        # first may recognise a stored bound generation.
        declared = declared_identity(identity=identity)
        # The preview recognises a generation exactly as the apply will, its session included.
        _require_reacquire(
            condition=not (gap := recognition_gap(observed, minted, declared=declared)), gap=gap
        )
        _require_reacquire(condition=not apply or authorize, gap="authorization_required")
        _require_reacquire(
            condition=not apply
            or (expect_head == coordinates["head"] and expect_snapshot == snapshot),
            gap="lease_reacquire_snapshot_drift",
        )
        continuation = shlex.join(
            (
                *derive_command,
                "--expect-head",
                coordinates["head"],
                "--expect-snapshot",
                snapshot,
                "--expires-at",
                expected_lease.expires_at.isoformat(),
                "--authorize",
                "--apply",
            )
        )
        if not apply:
            return {
                "verdict": "pass",
                "state": "planned",
                "head": coordinates["head"],
                "snapshot": snapshot,
                "expires_at": expected_lease.expires_at.isoformat(),
                "coordinates": coordinates,
                "required_gaps": [],
                "next_action": continuation,
            }
        wrote = True
        lease, recognized = acquire_or_recognize_lease(
            database, lease=minted, recheck=recheck, declared=declared
        )
        committed = True
        control = Path(coordinates["control_root"])
        after = {"coordinates": coordinates, "lease": lease}
        attestation = next(
            (
                item
                for item in read_attestation_set(control)[1]
                if item.predicate == "lane-resolution:reacquire"
                and item.verdict == "pass"
                and item.payload.body.get("repository") == coordinates["repository"]
                and item.payload.body.get("output") == after
            ),
            None,
        )
        if attestation is None:
            attestation = issue_native_effect(
                control,
                effect=NativeEffect(
                    predicate="lane-resolution:reacquire",
                    operation="reacquire",
                    command=("ethos", "lane", "lease", "reacquire"),
                    subject={"branch": coordinates["branch"]},
                    before={"coordinates": coordinates, "lease_state": observed.state},
                    after=after,
                ),
                state="recognized" if recognized else "applied",
                commitment_digest=None,
                repository_id=coordinates["repository"],
            )
            record_attestations(control, (attestation,))
        return {
            "verdict": "pass",
            "state": "recognized" if recognized else "acquired",
            "lease": lease,
            "attestation": attestation.model_dump(mode="json"),
            "head": coordinates["head"],
            "snapshot": snapshot,
            "required_gaps": [],
            "next_action": _lane_status(path),
        }
    except (OSError, sqlite3.Error, RuntimeError, subprocess.SubprocessError, ValueError) as error:
        return _refusal(
            error,
            root=root,
            path=path,
            coordinates=coordinates,
            existing=existing,
            lease=lease,
            committed=committed,
            wrote=wrote,
            continuation=continuation,
            holder_ref=holder_ref,
        )


def _refusal(
    error: BaseException,
    *,
    root: Path,
    path: Path,
    coordinates: dict[str, str],
    existing: dict[str, object],
    lease: dict[str, object],
    committed: bool,
    continuation: str,
    holder_ref: str,
    wrote: bool = False,
    diagnostics: list[dict[str, str]] | None = None,
) -> dict[str, object]:
    """Report a refused reacquire with the one step that resolves it.

    A schema refusal names the hook install. An identity refusal names its own step, as every
    lane write does: the takeover for another session's generation, the rebind for one whose
    binding cannot be read and whose label names this session. Anything else names the derived
    reacquire again.
    """
    gaps = list(refused_gaps(error))
    carried: list[dict[str, str]] = list(diagnostics or [])
    if isinstance(error, sqlite3.Error):
        # The store is first read after the coordinates, so a store refusal always has its lane.
        gaps, carried = store_refusal(coordinates["branch"], error)
    if isinstance(error, CommitUncertainError):
        # The write's commit failed, so its own condition is carried beside the code: the report
        # does not know whether the generation landed, and says so through the verdict below.
        carried = [store_unavailable_diagnostic(error.cause), *carried]
    if str(error).startswith("state_schema_"):
        continuation = shlex.join(("ethos", "hook", "install", "--root", str(root), "--json"))
    identity = identity_gaps_of(gaps)
    step = identity_step(
        identity,
        root=root,
        branch=coordinates.get("branch", ""),
        lease=existing,
        actor=holder_ref,
    )
    # An identity refusal never names the command that just failed: repeating it as the same
    # caller refuses again. Where no identity step can be named, the caller reads the lane the
    # command addresses, which is its worktree, not the accepted root it runs from.
    status = _lane_status(path)
    # Only a store refusal inside the write transaction, before its commit, is an outcome this
    # report knows: its transaction rolled back. A read that failed never observed the store,
    # and a commit that failed may have landed, so neither is reported as a refusal.
    known = isinstance(error, ValueError) or (
        wrote and isinstance(error, sqlite3.Error) and not committed
    )
    return {
        "verdict": "block" if known else "unknown",
        "state": "partial_transition" if committed else "blocked",
        "lease": lease if committed else {},
        "coordinates": coordinates,
        "required_gaps": gaps,
        "next_action": step or (status if identity else continuation),
        **({"diagnostics": carried} if carried else {}),
    }


def _lane_status(path: Path) -> str:
    """The command that reads the lane a reacquire addresses: its worktree, not the root."""
    return shlex.join(("ethos", "status", "--root", str(path), "--json"))
