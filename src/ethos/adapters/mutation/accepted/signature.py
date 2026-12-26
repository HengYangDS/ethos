"""Recover one accepted signature through existing native and Git effect owners."""

import shlex
import subprocess
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING
from typing import cast

from filelock import FileLock
from filelock import Timeout

from ethos.adapters.actor import process_actor
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.attestation_lifetime import REBUILD_KEY
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestation_once
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.repo.commit.history import history_repair_coordinates
from ethos.adapters.repo.commit.history import prepare_history_repair
from ethos.adapters.repo.commit.signature import ATTEMPT
from ethos.adapters.repo.commit.signature import RESULT
from ethos.adapters.repo.commit.signature import observe_signature_effects
from ethos.adapters.repo.commit.signature import signature_coordinates
from ethos.adapters.repo.commit.signature import signature_plan
from ethos.adapters.repo.commit.signature import signature_record_coordinates
from ethos.adapters.repo.commit.signature import validate_signature_coordinates
from ethos.adapters.repo.commit.signature import validate_signature_result
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.git_ref_worktrees import sync_ref_worktrees
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.outcome import present
from ethos.contracts.outcome import require
from ethos.contracts.semantic import Attestation
from ethos.contracts.semantic import canonical_json_digest

if TYPE_CHECKING:
    from collections.abc import Mapping


def repair_record(
    predicate: str, coordinates: dict[str, object], *, subject: str = "", **result: object
) -> Attestation:
    """Issue one attempt or result over its coordinates; a rebuild names its own subject."""
    now = datetime.now(UTC)
    return Attestation.issue(
        {
            "schema_version": 2,
            "predicate": predicate,
            "verifier": str(coordinates["actor"]),
            "subject": subject or f"signature-repair:{canonical_json_digest(coordinates)}",
            "issued_at": now,
            "valid_from": now,
            "valid_until": None,
            "verdict": "pass",
            "payload": {"kind": predicate, "body": {"coordinates": coordinates, **result}},
            "relations": (),
            "advisories": (),
            "evidence_refs": (f"git:{coordinates['old']}",),
            "commitment_digest": None,
            "facts_digest": canonical_json_digest(coordinates),
            "plan_digest": result.get("plan_digest"),
            "policy_digest": coordinates["policy_sha256"],
            "effect_digest": None,
            "mints_authority": False,
        }
    )


def _records(root: Path, old: str, actor: str) -> tuple[Attestation | None, Attestation | None]:
    _, values = read_attestation_set(root)
    selected = []
    for item in values:
        if item.predicate not in {ATTEMPT, RESULT} or item.subject.startswith(REBUILD_KEY):
            continue
        coordinates = signature_record_coordinates(item)
        if coordinates["old"] != old:
            continue
        require(coordinates["actor"] == actor, "signature_repair_actor_mismatch")
        require(coordinates["root"] == root.as_posix(), "signature_repair_root_mismatch")
        selected.append(item)
    attempts = [item for item in selected if item.predicate == ATTEMPT]
    results = [item for item in selected if item.predicate == RESULT]
    require(len(attempts) <= 1 and len(results) <= 1, "signature_repair_evidence_ambiguous")
    attempt, result = next(iter(attempts), None), next(iter(results), None)
    if attempt:
        require(attempt.plan_digest is None, "signature_repair_evidence_invalid")
    if result:
        require(
            attempt is not None
            and attempt.payload.body["coordinates"] == result.payload.body["coordinates"],
            "signature_repair_attempt_mismatch",
        )
        validate_signature_result(root, result, actor)
    return attempt, result


def _apply(
    root: Path,
    coordinates: dict[str, object],
    attempt: Attestation | None,
    result: Attestation | None,
) -> dict[str, object]:
    old, actor, replacement = str(coordinates["old"]), str(coordinates["actor"]), ""
    try:
        if result is None:
            if attempt is None:
                record_attestation_once(root, repair_record(ATTEMPT, coordinates))
                validate_signature_coordinates(root, coordinates, actor)
            history = cast("Mapping[str, object]", coordinates["history"])
            prepared = prepare_history_repair(
                root,
                old,
                corrections=cast("Mapping[str, object]", history["corrections"]),
                recover=attempt is not None,
            )
            replacement = str(prepared["replacement"])
            validate_signature_coordinates(root, coordinates, actor, replacement)
            plan = signature_plan(root, coordinates, replacement)
            result = repair_record(
                RESULT,
                coordinates,
                replacement=replacement,
                plan=plan.model_dump(mode="json"),
                plan_digest=plan.digest,
            )
            record_attestations(root, (result,))
        else:
            replacement = str(result.payload.body["replacement"])
            plan = validate_signature_result(root, result, actor)
        validate_signature_coordinates(root, coordinates, actor, replacement)
        effect_result = execute_git_effect(root, plan, issuer=actor)
        synced = []
        for item in cast("list[dict[str, str]]", coordinates["worktrees"]):
            observed = sync_ref_worktrees(
                root, (Path(item["path"]),), item["branch"], replacement, old
            )
            require(
                observed["worktree_sync"] == "synced",
                f"signature_repair_worktree_sync_failed:{item['path']}",
            )
            synced.extend(cast("list[object]", observed["worktrees"]))
        validate_signature_coordinates(root, coordinates, actor, replacement)
        return {
            "verdict": "pass",
            "state": "signature_repaired",
            "head": replacement,
            "previous_head": old,
            "required_gaps": [],
            "worktrees": synced,
            "attestation": effect_result.model_dump(mode="json"),
            "next_action": (
                f"ethos prove --root {shlex.quote(str(root))} --execute "
                f"--expect-head {replacement} --json"
            ),
        }

    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        return _failure(
            root,
            old,
            error,
            replacement=replacement,
            attempted=True,
            coordinates=coordinates,
        )


def repair_signature(
    *,
    root: Path,
    expect_head: str,
    apply: bool = False,
    authorized: bool = False,
    corrections: Mapping[str, object] | None = None,
    reason: str = "",
    backup: Path | None = None,
) -> dict[str, object]:
    """Observe, execute or recover one authorized repair of selected accepted history.

    A recorded attempt continues without its request; a new repair names its corrections.
    """
    root = root.resolve()
    actor = process_actor()
    action = (
        f"ethos lane repair-signature --root {shlex.quote(str(root))} "
        f"--expect-head {expect_head} --apply --authorize --json"
    )
    try:
        require(bool(actor), "signature_repair_actor_required")
        require(not apply or authorized, "authorization_required")
        attempt, result = _records(root, expect_head, actor)
        saved = result or attempt
        history = None
        if corrections is not None:
            history = history_repair_coordinates(
                root,
                expect_head,
                corrections=corrections,
                reason=reason,
                backup=present(backup, "history_repair_backup_required"),
            )
        coordinates = (
            signature_record_coordinates(saved)
            if saved
            else signature_coordinates(
                root,
                expect_head,
                actor,
                history=present(history, "history_repair_corrections_required"),
            )
        )
        if history is not None:
            require(coordinates.get("history") == history, "history_repair_request_changed")
        new = str(result.payload.body["replacement"]) if result else ""
        validate_signature_coordinates(root, coordinates, actor, new)
        if not apply:
            return {
                "verdict": "pass",
                "state": "ready_to_repair",
                "head": current_tracked_head(root),
                "coordinates": coordinates,
                "required_gaps": [],
                "next_action": action,
            }
        lock = local_state_root(root) / "signature-repair.lock"
        lock.parent.mkdir(parents=True, exist_ok=True)
        with FileLock(str(lock), mode=0o600, blocking=False):
            attempt, result = _records(root, expect_head, actor)
            new = str(result.payload.body["replacement"]) if result else ""
            validate_signature_coordinates(root, coordinates, actor, new)
            return _apply(root, coordinates, attempt, result)
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError, Timeout) as error:
        return _failure(root, expect_head, error)


def _failure(
    root: Path,
    old: str,
    error: Exception,
    *,
    replacement: str = "",
    attempted: bool = False,
    coordinates: dict[str, object] | None = None,
) -> dict[str, object]:
    gap = str(error) or type(error).__name__
    evidence = error.evidence() if isinstance(error, ProcessExecutionError) else {}
    waiting = isinstance(error, Timeout)
    unknown = not waiting and (
        attempted or isinstance(error, (OSError, subprocess.SubprocessError))
    )
    action = (
        f"ethos lane repair-signature --root {shlex.quote(str(root))} "
        f"--expect-head {shlex.quote(old)} --apply --authorize --json"
    )
    if gap == "history_repair_corrections_required":
        action = (
            f"ethos lane repair-signature --root {shlex.quote(str(root))} --expect-head {old} "
            f'--corrections <file: {{"{old}": {{"resign": true}}}}> --reason <text> '
            "--backup <absolute-bundle-path> --json"
        )
    return {
        "verdict": "unknown" if unknown else "block",
        "state": "waiting" if waiting else "partial_transition" if unknown else "blocked",
        "head": current_tracked_head(root),
        "previous_head": old,
        "replacement": replacement,
        "error": evidence or {"cause": str(error)},
        "effects": observe_signature_effects(root, coordinates, replacement) if coordinates else {},
        "required_gaps": ["signature_repair_in_progress" if waiting else gap],
        "next_action": action,
        "boundary": "accepted-signature-repair",
        "mints_authority": False,
    }
