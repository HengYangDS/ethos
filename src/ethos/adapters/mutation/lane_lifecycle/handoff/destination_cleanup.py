"""Carrier cleanup transaction for failed cross-host handoff imports."""

import os
import sqlite3
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Any

from ethos.contracts.codes.gaps import names_registered_code
from ethos.contracts.outcome import error_verdict
from ethos.contracts.outcome import refuse
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.outcome import require

if TYPE_CHECKING:
    from collections.abc import Callable


from ethos.adapters.mutation.lane_lifecycle.handoff.package import lease_binding
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.adapters.repo.worktree_effects import remove_worktree
from ethos.adapters.repo.worktree_list import raw_worktree_records
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease_from_connection
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.lease.lifecycle.transitions import commit_or_uncertain
from ethos.adapters.store.state.lease.lifecycle.transitions import expected_current_lease
from ethos.adapters.store.state.schema import state_database
from ethos.adapters.store.state.schema import state_transaction
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate


def compensate_failed_import(
    *,
    destination: Path,
    manifest: dict[str, Any],
    worktree_path: Path,
    lease: dict[str, Any],
    object_environment: dict[str, str],
    run_git: Callable[..., Any],
    verify_destination_identity: Callable[..., None],
) -> None:
    """Remove only verified import carriers, then revoke the local lease.

    The Lease is checked before and after the git work, each under its own short transaction,
    so the carriers are removed while no write lock is held. A Lease that changed in between
    names `handoff_import_lease_left_behind` beside its own gap: the carriers are gone and the
    row is not, which no other gap describes. The revoke commits through the uncertain-commit
    path, so a commit that cannot be confirmed keeps its own code; any other failure whose
    message is registered keeps it too, and prose is folded into the compensation code.
    """
    try:
        binding = lease_binding(str(manifest["source_lane_ref"]), lease)
        database = state_database(destination)
        with state_transaction(database) as connection:
            expected_current_lease(connection, request=binding, require_expired=False)
        remove_import_carriers(
            destination,
            manifest,
            worktree_path,
            lease,
            object_environment=object_environment,
            run_git=run_git,
            verify_destination_identity=verify_destination_identity,
        )
    except (OSError, RuntimeError, sqlite3.Error, subprocess.SubprocessError, ValueError) as error:
        if not names_registered_code(str(error)):
            msg = "handoff_import_compensation_failed"
            raise ValueError(msg) from error
        if isinstance(error, ValueError):
            raise
        # A registered code raised as another type would pass the import's `except ValueError`
        # and replace its own failure; as a refusal it follows that failure with its verdict.
        refuse(*refused_gaps(error), cause=error, verdict=error_verdict(error))
    try:
        with state_transaction(database) as connection:
            try:
                expected_current_lease(connection, request=binding, require_expired=False)
            except ValueError as error:
                # A row the removal already dropped leaves nothing behind: the compensation's
                # contract is that none of the import's Lease remains, and one gone is met. A
                # row that is there is still held to the exact four coordinates.
                if not str(error).startswith("work_lane_missing_lease:"):
                    raise
            else:
                revoke_lease_from_connection(connection, request=binding)
                commit_or_uncertain(connection, binding.branch)
    except CommitUncertainError as error:
        # A `RuntimeError` would pass the import's `except ValueError` and replace its own failure;
        # as an `unknown` refusal it follows that failure and keeps the merged verdict unknown.
        refuse(str(error), cause=error, verdict="unknown")
    except (OSError, RuntimeError, sqlite3.Error, ValueError) as error:
        if not names_registered_code(str(error)):
            msg = "handoff_import_compensation_failed"
            raise ValueError(msg) from error
        refuse("handoff_import_lease_left_behind", *refused_gaps(error), cause=error)


def remove_import_carriers(
    destination: Path,
    manifest: dict[str, Any],
    worktree_path: Path,
    lease: dict[str, Any],
    *,
    object_environment: dict[str, str],
    run_git: Callable[..., Any],
    verify_destination_identity: Callable[..., None],
) -> None:
    """Remove the exact worktree and ref created by a failed import."""
    branch, head = str(manifest["source_lane_ref"]), str(manifest["source_head"])
    present = os.path.lexists(worktree_path)
    record = import_worktree_record(destination, worktree_path, run_git=run_git)
    require(present == bool(record), "handoff_import_compensation_failed")
    if record:
        unsafe = (
            worktree_path.is_symlink()
            or not worktree_path.is_dir()
            or record.get("branch") != branch
            or record.get("HEAD") != head
            or any(flag in record for flag in ("locked", "prunable"))
        )
        require(not unsafe, "handoff_import_compensation_failed")
        verify_destination_identity(
            destination,
            worktree_path,
            manifest,
            object_environment=object_environment,
        )
        status = run_git(
            worktree_path,
            "status",
            "--porcelain",
            "-uall",
            "--ignored=matching",
            check=False,
            env=object_environment,
        )
        require(
            not status.returncode and not status.stdout.strip(),
            "handoff_import_compensation_failed",
        )
        remove_worktree(
            destination,
            worktree_path,
            branch=branch,
            head=head,
            environment=object_environment,
            runner=run_git,
        )
    require(
        not os.path.lexists(worktree_path)
        and not import_worktree_record(destination, worktree_path, run_git=run_git),
        "handoff_import_compensation_failed",
    )
    ref = f"refs/heads/{branch}"
    observed = run_git(
        destination,
        "show-ref",
        "--verify",
        "--quiet",
        ref,
        check=False,
        env=object_environment,
    )
    require(observed.returncode in {0, 1}, "handoff_import_compensation_failed")
    if observed.returncode == 0:
        actual = run_git(destination, "rev-parse", ref, env=object_environment).stdout.strip()
        require(actual == head, "handoff_import_compensation_failed")
        effect = GitEffect(updates={ref: GitRefUpdate(expected=head, desired="0" * len(head))})
        execution_head = run_git(destination, "rev-parse", "HEAD").stdout.strip()
        plan = compile_observed_git_effect(
            destination,
            None,
            effect,
            head=execution_head,
            prior_attestations={},
            policy={
                "operation": "lane.retire",
                "branch": branch,
                "execution_branch": run_git(destination, "branch", "--show-current").stdout.strip(),
            },
            values={"lease_generation": lease_generation(lease)},
        )
        execute_git_effect(
            destination,
            plan,
            issuer=str(lease["holder_ref"]),
            environment=object_environment,
        )
    absent = run_git(
        destination,
        "show-ref",
        "--verify",
        "--quiet",
        ref,
        check=False,
        env=object_environment,
    )
    require(absent.returncode == 1, "handoff_import_compensation_failed")


def import_worktree_record(
    destination: Path, target: Path, *, run_git: Callable[..., Any]
) -> dict[str, str]:
    """Return the unique Git worktree record for a destination path."""
    records = raw_worktree_records(
        destination, runner=run_git, gap="handoff_import_compensation_failed"
    )
    require(
        all({"worktree", "HEAD"} <= record.keys() for record in records),
        "handoff_import_compensation_failed",
    )
    matches = [
        record for record in records if Path(record["worktree"]).resolve() == target.resolve()
    ]
    require(len(matches) <= 1, "handoff_import_compensation_failed")
    record = matches[0] if matches else {}
    if record:
        record["branch"] = record.get("branch", "").removeprefix("refs/heads/")
    return record
