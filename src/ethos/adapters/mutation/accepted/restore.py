"""Restore the accepted ref to its latest attested head through recorded evidence."""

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
from ethos.adapters.repo.attestation_set import record_attestation_once
from ethos.adapters.repo.commit.accepted_restore import RESTORE
from ethos.adapters.repo.commit.accepted_restore import applied_restore
from ethos.adapters.repo.commit.accepted_restore import restore_coordinates
from ethos.adapters.repo.commit.accepted_restore import restore_plan
from ethos.adapters.repo.commit.accepted_restore import validate_restore_coordinates
from ethos.adapters.repo.commit.accepted_restore import validate_restore_result
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.git_ref_worktrees import sync_ref_worktrees
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.outcome import os_error_gap
from ethos.contracts.outcome import require
from ethos.contracts.semantic import Attestation
from ethos.contracts.semantic import canonical_json_digest

if TYPE_CHECKING:
    from ethos.contracts.plan import TransitionPlan


def restore_record(coordinates: dict[str, object], plan: TransitionPlan) -> Attestation:
    now = datetime.now(UTC)
    return Attestation.issue(
        {
            "schema_version": 2,
            "predicate": RESTORE,
            "verifier": str(coordinates["actor"]),
            "subject": f"accepted-restore:{canonical_json_digest(coordinates)}",
            "issued_at": now,
            "valid_from": now,
            "valid_until": None,
            "verdict": "pass",
            "payload": {
                "kind": RESTORE,
                "body": {
                    "coordinates": coordinates,
                    "plan": plan.model_dump(mode="json"),
                    "plan_digest": plan.digest,
                },
            },
            "relations": (),
            "advisories": (),
            "evidence_refs": (f"git:{coordinates['old']}", f"git:{coordinates['attested']}"),
            "commitment_digest": None,
            "facts_digest": canonical_json_digest(coordinates),
            "plan_digest": plan.digest,
            "policy_digest": coordinates["policy_sha256"],
            "effect_digest": None,
            "mints_authority": False,
        }
    )


def restore_accepted(
    *, root: Path, expect_head: str, apply: bool = False, authorized: bool = False
) -> dict[str, object]:
    """Observe or apply one authorized return of the accepted ref to its attested head."""
    root = root.resolve()
    actor = process_actor()
    action = (
        f"ethos lane restore-accepted --root {shlex.quote(str(root))} "
        f"--expect-head {shlex.quote(expect_head)} --apply --authorize --json"
    )
    moved = False
    try:
        require(bool(actor), "accepted_restore_actor_required")
        require(not apply or authorized, "authorization_required")
        require(current_tracked_head(root) == expect_head, "accepted_restore_head_mismatch")
        if not apply:
            coordinates = restore_coordinates(root, expect_head, actor)
            validate_restore_coordinates(root, coordinates, actor)
            return {
                "verdict": "pass",
                "state": "ready_to_restore",
                "head": expect_head,
                "attested_head": coordinates["attested"],
                "coordinates": coordinates,
                "required_gaps": [],
                "next_action": action,
            }
        lock = local_state_root(root) / "accepted-restore.lock"
        lock.parent.mkdir(parents=True, exist_ok=True)
        with FileLock(str(lock), mode=0o600, blocking=False):
            require(current_tracked_head(root) == expect_head, "accepted_restore_head_mismatch")
            resumed = applied_restore(root, expect_head, actor)
            if resumed is not None:
                coordinates, plan, effect_result = resumed
                moved = True
                if effect_result is None:
                    effect_result = execute_git_effect(root, plan, issuer=actor)
            else:
                coordinates = restore_coordinates(root, expect_head, actor)
                validate_restore_coordinates(root, coordinates, actor)
                plan = restore_plan(root, coordinates)
                record = record_attestation_once(root, restore_record(coordinates, plan))
                validate_restore_result(root, record, actor)
                effect_result = execute_git_effect(root, plan, issuer=actor)
                moved = True
            attested = str(coordinates["attested"])
            old = str(coordinates["old"])
            synced = []
            for item in cast("list[dict[str, str]]", coordinates["worktrees"]):
                observed = sync_ref_worktrees(
                    root, (Path(item["path"]),), item["branch"], attested, old
                )
                require(
                    observed["worktree_sync"] == "synced",
                    f"accepted_restore_worktree_sync_failed:{item['path']}",
                )
                synced.extend(cast("list[object]", observed["worktrees"]))
            return {
                "verdict": "pass",
                "state": "accepted_restored",
                "head": attested,
                "previous_head": old,
                "attested_head": attested,
                "required_gaps": [],
                "worktrees": synced,
                "attestation": effect_result.model_dump(mode="json"),
                "next_action": (
                    f"ethos prove --root {shlex.quote(str(root))} --execute "
                    f"--expect-head {attested} --json"
                ),
            }
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError, Timeout) as error:
        return _failure(root, expect_head, error, action=action, moved=moved)


def _failure(
    root: Path, old: str, error: Exception, *, action: str, moved: bool = False
) -> dict[str, object]:
    waiting = isinstance(error, Timeout)
    if waiting:
        gap = "accepted_restore_in_progress"
    elif isinstance(error, OSError):
        # The message names a path, and no repository's path leaves the result: the name stays.
        gap = os_error_gap("accepted_restore_unreadable", error)
    else:
        gap = str(error) or type(error).__name__
    evidence = error.evidence() if isinstance(error, ProcessExecutionError) else {}
    try:
        head = current_tracked_head(root)
    except OSError, ValueError:
        # Reporting a failure must not fail: an unreadable root leaves the head unknown.
        head = ""
    partial = moved or gap.startswith("git_effect_partial_effect_uncompensated")
    if partial and head and head != old:
        action = (
            f"ethos lane restore-accepted --root {shlex.quote(str(root))} "
            f"--expect-head {shlex.quote(head)} --apply --authorize --json"
        )
    return {
        "verdict": "block",
        "state": "waiting" if waiting else "partial_transition" if partial else "blocked",
        "head": head,
        "previous_head": old,
        "error": evidence or {"cause": gap},
        "required_gaps": [gap],
        "next_action": action,
        "boundary": "accepted-ref-restore",
        "mints_authority": False,
    }
