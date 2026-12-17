"""Receipt-backed execution of one monotonic Work Lane retirement."""

import hashlib
import os
import sqlite3
from functools import partial
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Literal
from typing import cast

from filelock import FileLock
from filelock import Timeout

import ethos.adapters.mutation.lane_retirement.effects as effects
from ethos.adapters.actor import process_actor
from ethos.adapters.holder_identity import holder_gaps
from ethos.adapters.mutation.lane_lifecycle.lease.diagnostics import store_refusal
from ethos.adapters.mutation.lane_retirement.content import remove_reviewed_content
from ethos.adapters.mutation.lane_retirement.continuation import retirement_continuation
from ethos.adapters.mutation.lane_retirement.manifest import expanded_content
from ethos.adapters.mutation.lane_retirement.manifest import release_manifest
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.git import GitExecutionError
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effects import admit_git_effect
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.profile import repository_identity
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.adapters.repo.worktree_effects import remove_worktree
from ethos.adapters.repo.worktree_list import raw_worktree_records
from ethos.adapters.store.content_addressed import write_content_addressed
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease_from_connection
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.adapters.store.state.lease.projection import observe_lease_from_connection
from ethos.adapters.store.state.schema import local_state_root
from ethos.adapters.store.state.schema import state_database
from ethos.adapters.store.state.schema import state_transaction
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.digest import is_sha256_hex
from ethos.contracts.outcome import Outcome
from ethos.contracts.outcome import outcome_of
from ethos.contracts.outcome import refuse
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.retirement import AcceptedState
from ethos.contracts.retirement import CarrierState
from ethos.contracts.retirement import OpenFileBoundary
from ethos.contracts.retirement import RetirementObservation
from ethos.contracts.retirement import RetirementOperation
from ethos.contracts.retirement import RetirementProgress
from ethos.contracts.semantic import canonical_json_bytes
from ethos.contracts.semantic import model_digest
from ethos.contracts.value import mutable_json
from ethos.contracts.verdict import report_verdict
from ethos.normalization.coercion import string_sequence

if TYPE_CHECKING:
    from collections.abc import Mapping


# The failure keys that the report's own verdict and gaps replace.
_OUTCOME_KEYS = frozenset(("verdict", "required_gaps"))
# What a retirement's own steps can raise; a busy or unreadable state store is a refusal too.
_OPERATION_ERRORS = (GitExecutionError, OSError, RuntimeError, TypeError, ValueError, sqlite3.Error)


def retirement_failure(error: Exception, *, branch: str = "") -> dict[str, object]:
    """Keep failure evidence, every gap and its verdict class apart from retirement progress."""
    if isinstance(error, sqlite3.Error):
        gaps, carried = store_refusal(branch, error)
        return {"verdict": "block", "required_gaps": gaps, "diagnostics": carried}
    timed_out = isinstance(error, Timeout)
    failed = Outcome.of("block", "lane_retirement_in_progress") if timed_out else outcome_of(error)
    result: dict[str, object] = {
        "verdict": failed.verdict,
        "required_gaps": list(failed.gaps),
        "stderr": str(error),
    }
    if isinstance(error, ProcessExecutionError):
        result["process_failure"] = error.evidence()
    return result


def _receipt(store: Path, value: object, *, collision: str) -> dict[str, object]:
    payload = canonical_json_bytes(value)
    digest = hashlib.sha256(payload).hexdigest()
    path = write_content_addressed(store / f"{digest}.json", payload, collision=collision)
    return {
        "path": path.as_posix(),
        "sha256": f"sha256:{digest}",
        "size_bytes": len(payload),
        "media_type": "application/json",
    }


def operation_store(root: Path) -> Path:
    """Return the sole immutable request store for lane retirement."""
    return local_state_root(root) / "requests" / "lane-retirement"


def persist_operation(root: Path, request: RetirementOperation) -> dict[str, object]:
    """Persist the exact operation before any destructive effect."""
    return _receipt(
        operation_store(root),
        request.model_dump(mode="json"),
        collision="lane_retirement_receipt_collision",
    )


def verified_bytes(store: Path, path: str, sha256: str) -> bytes:
    """Return one content-addressed record's bytes from exactly this store, or refuse."""
    candidate = Path(path).expanduser().resolve()
    digest = sha256.removeprefix("sha256:")
    if (
        not is_sha256_hex(digest)
        or candidate.parent != store.resolve()
        or candidate.name != f"{digest}.json"
    ):
        refuse("lane_retirement_receipt_path_invalid")
    try:
        payload = candidate.read_bytes()
    except OSError as error:
        message = "lane_retirement_receipt_missing"
        raise ValueError(message) from error
    if hashlib.sha256(payload).hexdigest() != digest:
        refuse("lane_retirement_receipt_sha256_mismatch")
    return payload


def load_operation(root: Path, path: str, sha256: str) -> RetirementOperation:
    """Load one current receipt only from this repository's operation store."""
    try:
        return RetirementOperation.model_validate_json(
            verified_bytes(operation_store(root), path, sha256)
        )
    except ValueError as error:
        if str(error).startswith("lane_retirement_receipt_"):
            raise
        message = "lane_retirement_receipt_invalid"
        raise ValueError(message) from error


def persist_progress(
    root: Path, request: RetirementOperation, progress: RetirementProgress
) -> dict[str, object]:
    """Persist one immutable observed progress snapshot."""
    store = local_state_root(root) / "operations" / "lane-retirement" / model_digest(request)
    return _receipt(
        store,
        progress.model_dump(mode="json"),
        collision="lane_retirement_progress_collision",
    )


def _removal_observation(root: Path, request: RetirementOperation) -> OpenFileBoundary | None:
    """Return the one boundary this request's verified snapshots record for its removal."""
    store = local_state_root(root) / "operations" / "lane-retirement" / model_digest(request)
    recorded: set[OpenFileBoundary] = set()
    for path in store.glob("*.json"):
        try:
            snapshot = RetirementProgress.model_validate_json(
                verified_bytes(store, str(path), path.stem)
            )
        except ValueError:
            # Recovery acts on current facts; an unverifiable snapshot only reports nothing.
            continue
        if "remove_worktree" in snapshot.completed_effects and snapshot.open_file_observation:
            recorded.add(snapshot.open_file_observation)
    return recorded.pop() if len(recorded) == 1 else None


def persist_terminal_receipt(
    root: Path, request: RetirementOperation, progress: RetirementProgress
) -> dict[str, object]:
    """Persist the self-contained terminal result for one retirement."""
    return _receipt(
        local_state_root(root) / "receipts" / "lane-retirement",
        {
            "schema_version": 1,
            "kind": "lane-retirement-receipt",
            "request": request.model_dump(mode="json"),
            "progress": progress.model_dump(mode="json"),
        },
        collision="lane_retirement_terminal_receipt_collision",
    )


def reduce_progress(
    request: RetirementOperation, observation: RetirementObservation
) -> RetirementProgress:
    """Reduce current carrier facts into one monotonic operation state."""
    if request.worktree_initial == "unbound" and observation.worktree_state != "absent":
        refuse("retirement_operation_state_drift")
    if request.lease_state == "missing" and observation.lease_state != "absent":
        refuse("retirement_operation_state_drift")
    states = {
        "remove_worktree": observation.worktree_state,
        "delete_ref": observation.ref_state,
        "revoke_lease": observation.lease_state,
    }
    if observation.accepted_state not in {"expected", "advanced"} or any(
        states[effect] in {"moved", "unavailable"} for effect in request.effects
    ):
        refuse("retirement_operation_state_drift")
    completed = tuple(effect for effect in request.effects if states[effect] == "absent")
    remaining = tuple(effect for effect in request.effects if states[effect] == "expected")
    completion_flags = tuple(effect in completed for effect in request.effects)
    if completion_flags != tuple(sorted(completion_flags, reverse=True)):
        refuse("retirement_operation_state_drift")
    state = "terminal" if not remaining else "partial_transition" if completed else "ready"
    return RetirementProgress(
        request_digest=model_digest(request),
        state=state,
        observation=observation,
        completed_effects=completed,
        remaining_effects=remaining,
    )


def _require_accepted_coordinate(progress: RetirementProgress) -> None:
    """Fail closed before any remaining worktree or ref deletion once accepted advanced."""
    if progress.observation.accepted_state != "expected" and {
        "remove_worktree",
        "delete_ref",
    } & set(progress.remaining_effects):
        refuse("retirement_accepted_coordinate_drift")


def _lease_outcome(root: Path, request: RetirementOperation) -> CarrierState:
    if not request.branch:
        return "absent"
    current = observe_lease(state_database(root), request.branch)
    if request.lease_state == "missing":
        return "absent" if current.state == "missing" else "moved"
    if current.state == "missing":
        return "absent"
    if current.state == "unknown":
        return "unavailable"
    return "expected" if lease_generation(current.record()) == dict(request.lease) else "moved"


def _worktree_outcome(root: Path, request: RetirementOperation) -> CarrierState:
    try:
        records = raw_worktree_records(root, runner=run_git)
    except ValueError:
        return "unavailable"
    matches = tuple(
        record
        for record in records
        if (
            str(record.get("branch") or "").removeprefix("refs/heads/") == request.branch
            if request.branch
            else record.get("worktree") == request.worktree_path
        )
    )
    if request.worktree_initial == "unbound":
        return "absent" if not matches else "moved"
    target = Path(request.worktree_path)
    if target.is_symlink():
        return "moved"
    if len(matches) != 1:
        return "moved" if matches or os.path.lexists(target) else "absent"
    record = matches[0]
    return (
        "expected"
        if Path(str(record.get("worktree") or "")).resolve() == target.resolve()
        and record.get("HEAD") == request.head
        and (bool(request.branch) or ("detached" in record and "branch" not in record))
        and "locked" not in record
        and ("prunable" not in record or not os.path.lexists(target) or request.reviewed_content)
        else "moved"
    )


def _ref_outcome(root: Path, ref: str, expected: str) -> CarrierState:
    observed = run_git(root, "rev-parse", "--verify", "--quiet", ref, check=False)
    if observed.returncode == 0:
        return "expected" if observed.stdout.strip() == expected else "moved"
    return "absent" if observed.returncode == 1 else "unavailable"


def _accepted_outcome(root: Path, request: RetirementOperation) -> AcceptedState:
    """Distinguish a fast-forward of the accepted ref from any other move."""
    ref = f"refs/heads/{request.accepted_branch}"
    observed = _ref_outcome(root, ref, request.accepted_head)
    if observed != "moved":
        return observed
    advanced = run_git(root, "merge-base", "--is-ancestor", request.accepted_head, ref, check=False)
    return "advanced" if advanced.returncode == 0 else "moved"


def observe_operation(root: Path, request: RetirementOperation) -> RetirementObservation:
    """Observe all retirement carriers from the surviving control root."""
    control = Path(request.control_root)
    return RetirementObservation(
        worktree_state=_worktree_outcome(control, request),
        ref_state=(
            _ref_outcome(control, f"refs/heads/{request.branch}", request.head)
            if request.branch
            else "absent"
        ),
        lease_state=_lease_outcome(root, request),
        accepted_state=_accepted_outcome(control, request),
    )


def _current_actor(request: RetirementOperation) -> bool:
    authority = cast("Mapping[str, object]", request.authority)
    return bool(authority.get("actor")) and process_actor() == str(authority.get("actor"))


def _require_current_holder(
    control: Path, request: RetirementOperation, progress: RetirementProgress
) -> None:
    """Refuse while the Lease remains and its binding names another session than this caller's.

    Once the Lease is revoked nothing is left to bind the caller to; while it remains, it decides
    as it does for every lane write, after the receipt's roots and state were read as current.
    """
    if "revoke_lease" not in progress.remaining_effects:
        return
    observed = observe_lease(state_database(control), request.branch)
    # Design D3 decides a Lease in state valid or expired by the same holder comparison; only a
    # Lease the store reports missing may pass without one, because it records no generation whose
    # binding could be compared. Any other state, an unknown observation included, is refused.
    if observed.state not in {"valid", "expired", "missing"}:
        refuse(f"work_lane_lease_unknown:{request.branch}")
    if observed.state == "missing":
        return
    actor = str(cast("Mapping[str, object]", request.authority).get("actor") or "")
    if gaps := holder_gaps(observed.record(), branch=request.branch, actor=actor):
        refuse(*gaps)


def _git_plan(request: RetirementOperation) -> TransitionPlan:
    return TransitionPlan.model_validate(mutable_json(request.git_plan))


def preflight_operation(root: Path, request: RetirementOperation) -> RetirementProgress:
    """Return observed progress after validating process and authority coordinates."""
    if not _current_actor(request):
        refuse("foreign_work_lane_retire_authority_required")
    control = Path(request.control_root)
    execution_root = Path(request.execution_root)
    if request.worktree_path and execution_root.resolve() == Path(request.worktree_path).resolve():
        refuse("retirement_execution_root_is_target")
    for role, path in (("control", control), ("execution", execution_root)):
        unavailable = f"retirement_{role}_root_unavailable"
        if not path.is_absolute() or not path.is_dir() or path.is_symlink():
            refuse(unavailable)
        observed = run_git(
            path,
            "rev-parse",
            "--path-format=absolute",
            "--show-toplevel",
            "--git-common-dir",
            check=False,
        )
        coordinates = observed.stdout.splitlines()
        if observed.returncode or len(coordinates) != 2 or Path(coordinates[0]) != path.resolve():
            refuse(unavailable)
        if Path(coordinates[1]).resolve().as_posix() != request.repository_common_dir:
            refuse(
                "lane_retirement_receipt_repository_mismatch" if role == "control" else unavailable
            )
    if (
        request.repository_identity
        and repository_identity(control, tree_ref=request.accepted_head)
        != request.repository_identity
    ):
        refuse("lane_retirement_receipt_repository_mismatch")
    progress = reduce_progress(request, observe_operation(root, request))
    _require_accepted_coordinate(progress)
    _require_current_holder(control, request, progress)
    if "delete_ref" in progress.remaining_effects:
        effects.admit_deletion(execution_root, request.branch, request.head)
        admit_git_effect(execution_root, _git_plan(request))
    if "remove_worktree" in progress.remaining_effects:
        observation = effects.admit_reviewed_content(control, request)
        progress = progress.model_copy(update={"open_file_observation": observation})
    return progress


def remove_operation_worktree(root: Path, request: RetirementOperation) -> OpenFileBoundary | None:
    """Remove or recognize the target worktree; return the observation that admitted removal."""
    admissions: list[RetirementProgress] = []
    remove_worktree(
        Path(request.control_root),
        Path(request.worktree_path),
        branch=request.branch or "detached",
        head=request.head,
        admit=lambda: admissions.append(preflight_operation(root, request)),
        dispose=(
            partial(
                remove_reviewed_content,
                Path(request.worktree_path),
                expanded_content(Path(request.control_root), request.reviewed_content),
            )
            if request.reviewed_content
            else None
        ),
    )
    return admissions[-1].open_file_observation if admissions else None


def delete_operation_ref(_root: Path, request: RetirementOperation) -> None:
    """Delete or recognize the exact target ref through its admitted Git plan."""
    authority = cast("Mapping[str, object]", request.authority)
    execute_git_effect(
        Path(request.execution_root),
        _git_plan(request),
        issuer=str(authority["actor"]),
    )


def revoke_operation_lease(root: Path, request: RetirementOperation) -> None:
    """Revoke only the exact Lease after Git has reached terminal state."""
    lease = cast("Mapping[str, object]", request.lease)
    operation = LeaseOperationRequest(
        operation="revoke",
        branch=request.branch,
        holder_ref=str(lease["holder_ref"]),
        generation=int(str(lease["generation"])),
        expires_at=str(lease["expires_at"]),
        apply=True,
    )
    database = state_database(root)
    with state_transaction(database) as connection:
        current = observe_lease_from_connection(connection, request.branch)
        if current.state == "missing":
            connection.rollback()
            return
        revoke_lease_from_connection(connection, request=operation)
        connection.commit()


def _report(
    root: Path,
    request: RetirementOperation,
    request_receipt: Mapping[str, object],
    progress: RetirementProgress | None,
    *,
    failure: Mapping[str, object] | None = None,
    progress_receipt: Mapping[str, object] | None = None,
    terminal_receipt: Mapping[str, object] | None = None,
    released: Mapping[str, object] | None = None,
) -> dict[str, object]:
    partial = progress is not None and progress.state == "partial_transition"
    state = progress.state if progress is not None else "ready"
    if state == "terminal":
        state = "retired"
    elif failure and not partial:
        state = "blocked"
    outcome = Outcome.of("pass", *(["lane_retirement_partial"] if partial else [])).combine(
        Outcome.of(report_verdict(failure), *string_sequence(failure.get("required_gaps")))
        if failure
        else Outcome()
    )
    result: dict[str, object] = {
        "verdict": outcome.verdict,
        "state": state,
        "branch": request.branch,
        "head": request.head,
        "receipt": dict(request_receipt),
        "required_gaps": list(outcome.gaps),
        "next_action": retirement_continuation(root, request, request_receipt, progress, failure),
        "user_decision_required": progress is None or bool(progress.remaining_effects),
        **{key: value for key, value in (failure or {}).items() if key not in _OUTCOME_KEYS},
    }
    if progress is not None:
        result.update(
            progress_receipt=dict(progress_receipt or {}),
            terminal_receipt=dict(terminal_receipt or {}),
            **({"manifest_release": dict(released)} if released else {}),
            observed=progress.observation.model_dump(mode="json"),
            open_file_observation=(
                progress.open_file_observation.model_dump(mode="json")
                if progress.open_file_observation is not None
                else None
            ),
            completed_effects=list(progress.completed_effects),
            remaining_effects=list(progress.remaining_effects),
        )
    return result


def apply_operation(
    request: RetirementOperation,
    *,
    request_receipt: Mapping[str, object],
    apply: bool = True,
) -> dict[str, object]:
    """Converge one exact retirement under its repository-scoped lock."""
    control_root = Path(request.control_root)
    report = partial(_report, control_root, request, request_receipt)
    lock = local_state_root(control_root) / "operations" / "lane-retirement.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        acquired = FileLock(str(lock)).acquire(blocking=False)
    except Timeout as error:
        return report(None, failure=retirement_failure(error, branch=request.branch))
    with acquired:
        failure: dict[str, object] = {}
        terminal_receipt: dict[str, object] = {}
        released: dict[str, object] = {}
        observation: OpenFileBoundary | None = None
        try:
            progress = preflight_operation(control_root, request)
            if "remove_worktree" in progress.completed_effects:
                # A recovered run removes nothing, so it reports the removal it continues.
                progress = progress.model_copy(
                    update={"open_file_observation": _removal_observation(control_root, request)}
                )
            observation = progress.open_file_observation
            if not apply:
                return report(progress)
            progress_receipt = persist_progress(control_root, request, progress)
            actions = {
                "remove_worktree": remove_operation_worktree,
                "delete_ref": delete_operation_ref,
                "revoke_lease": revoke_operation_lease,
            }
            for effect in progress.remaining_effects:
                admitted = actions[effect](control_root, request)
                if effect == "remove_worktree":
                    observation = admitted
                progress = reduce_progress(
                    request, observe_operation(control_root, request)
                ).model_copy(update={"open_file_observation": observation})
                progress_receipt = persist_progress(control_root, request, progress)
                _require_accepted_coordinate(progress)
            if progress.state == "terminal":
                terminal_receipt = persist_terminal_receipt(control_root, request, progress)
                released = release_manifest(control_root, request)
        except _OPERATION_ERRORS as error:
            failure = retirement_failure(error, branch=request.branch)
            try:
                progress = reduce_progress(
                    request, observe_operation(control_root, request)
                ).model_copy(update={"open_file_observation": observation})
                progress_receipt = (
                    persist_progress(control_root, request, progress) if apply else {}
                )
            except _OPERATION_ERRORS:
                return report(None, failure=failure)
        return report(
            progress,
            failure=failure,
            progress_receipt=progress_receipt,
            terminal_receipt=terminal_receipt,
            released=released,
        )


def execute_retirement_operation(
    *,
    root: Path,
    receipt_path: str,
    receipt_sha256: str,
    apply: bool,
    authorized: bool,
    expected_mode: Literal["landed", "superseded", "abandon"] | None = None,
) -> dict[str, object]:
    """Apply or resume one receipt after authority and command-mode admission."""
    repo = root.resolve()
    receipt = {"path": receipt_path, "sha256": receipt_sha256}
    branch = ""
    try:
        if apply and not authorized:
            refuse("authorization_required")
        request = load_operation(repo, receipt_path, receipt_sha256)
        branch = request.branch
        if expected_mode is not None and request.mode != expected_mode:
            refuse("lane_retirement_receipt_mode_invalid")
        if not _current_actor(request):
            refuse("foreign_work_lane_retire_authority_required")
        return apply_operation(request, request_receipt=receipt, apply=apply)
    except _OPERATION_ERRORS as error:
        return {
            "verdict": "block",
            "state": "blocked",
            **retirement_failure(error, branch=branch),
            "receipt": receipt,
            "next_action": import_module(
                "ethos.adapters.mutation.lane_retirement.inline"
            ).inline_continuation(repo, receipt_path, receipt_sha256),
            "user_decision_required": False,
        }
