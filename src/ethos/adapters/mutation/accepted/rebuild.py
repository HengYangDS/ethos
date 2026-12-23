"""Apply a history rebuild that its record authorizes: keep, rewrite, prove, record, then move.

The first run passes readiness, so a wrong key, count, ref or peer leaves nothing behind. The
originals are kept before the attempt is recorded, and every new object is written and verified
before the result is recorded and one transaction moves the refs. A later run continues from what is
recorded: with a result it only moves the refs and synchronizes their worktrees.

A rollback is the inverse of that transaction, with a record of its own. It is open while every ref
stands at its rebuilt value and every peer at the state that the apply saw, and it is final.
"""

import shlex
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING
from typing import cast

from filelock import FileLock
from filelock import Timeout

from ethos.adapters.actor import process_actor
from ethos.adapters.mutation.accepted.signature import repair_record
from ethos.adapters.mutation.publication.observation import observe_remote_namespaces
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.attestation_lifetime import REBUILD_KEY
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestation_once
from ethos.adapters.repo.commit.rebuild.conservation import value_types_differ
from ethos.adapters.repo.commit.rebuild.objects import write_rewrite
from ethos.adapters.repo.commit.rebuild.originals import original_history
from ethos.adapters.repo.commit.rebuild.readiness import EXPIRED
from ethos.adapters.repo.commit.rebuild.readiness import judged_rebuild
from ethos.adapters.repo.commit.rebuild.readiness import record_path
from ethos.adapters.repo.commit.rebuild.side_store import keep_originals
from ethos.adapters.repo.commit.rebuild.side_store import require_originals
from ethos.adapters.repo.commit.rebuild.side_store import return_originals
from ethos.adapters.repo.commit.rebuild.transform import quoting
from ethos.adapters.repo.commit.rebuild.verification import UNDONE
from ethos.adapters.repo.commit.rebuild.verification import Rebuilt
from ethos.adapters.repo.commit.rebuild.verification import admitted_rebuild_plan
from ethos.adapters.repo.commit.rebuild.verification import rebuild_plan
from ethos.adapters.repo.commit.rebuild.verification import recorded_rebuild
from ethos.adapters.repo.commit.rebuild.verification import verified_rebuild
from ethos.adapters.repo.commit.signature import ATTEMPT
from ethos.adapters.repo.commit.signature import RESULT
from ethos.adapters.repo.git import committed_file_text
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.git_ref_worktrees import sync_ref_worktrees
from ethos.adapters.repo.git_ref_worktrees import worktree_sync_gap
from ethos.adapters.repo.worktree_list import raw_worktree_records
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.digest import file_sha256
from ethos.contracts.digest import text_sha256
from ethos.contracts.outcome import outcome_of
from ethos.contracts.outcome import present
from ethos.contracts.outcome import refuse
from ethos.contracts.outcome import require
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.plan import git_effect_from_plan
from ethos.repository.paradigm.peer_identity import occurrences
from ethos.repository.rebuild_record import parse_record
from ethos.repository.release.configuration import release_config
from ethos.repository.release.publication import publication_topology
from ethos.repository.release.publication import topology_remotes

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Mapping

    from ethos.adapters.repo.commit.rebuild.readiness import Judged
    from ethos.contracts.semantic import Attestation


# The refusals of the shared signing that carry a program's own words.
_PRINTED = frozenset({"signature_repair_signing_failed", "signature_repair_object_failed"})


def rebuild_history(
    root: Path, *, record: str, key: str, expect_head: str, backup: Path | None, authorized: bool
) -> dict[str, object]:
    """Apply one authorized rebuild of `expect_head`, or continue the one recorded for it."""
    root = root.resolve()

    def run(actor: str) -> dict[str, object]:
        require(authorized, "authorization_required")
        attempt, result, undone = _recorded(root, record, expect_head)
        require(undone is None, "rebuild_undone")
        if result is None:
            judged = judged_rebuild(root, record=record, key=key)
            going_on = {EXPIRED} if attempt is not None else set[str]()
            if set(cast("list[str]", judged.report["required_gaps"])) - going_on:
                return judged.report
            require(judged.report["head"] == expect_head, "expect_head_mismatch")
            bundle = present(backup, "history_repair_backup_required")
            require(bundle.is_file(), "history_repair_backup_required")
            result = _written(root, judged, actor, bundle, recover=attempt is not None)
        return _moved(root, result, actor)

    return _guarded(root, expect_head, run)


def undo_rebuild(
    root: Path, *, record: str, expect_head: str, apply: bool, authorized: bool
) -> dict[str, object]:
    """Preview or apply the inverse of the rebuild whose accepted head is `expect_head`."""
    root = root.resolve()

    def run(actor: str) -> dict[str, object]:
        require(authorized or not apply, "authorization_required")
        _attempt, result, undone = _recorded(root, record, expect_head)
        rebuilt = verified_rebuild(root, present(result, "rebuild_not_recorded"))
        if undone is None:
            require_originals(root, rebuilt.identity, rebuilt.olds, whole=True)
            _require_undoable(root, rebuilt)
        if not apply:
            old = rebuilt.refs[str(rebuilt.coordinates["accepted_ref"])][0]
            state = "ready_to_undo" if undone is None else "undone"
            return {"verdict": "pass", "state": state, "head": expect_head, "previous_head": old}
        if undone is None:
            return_originals(root, rebuilt.identity, rebuilt.olds)
            undone = record_attestation_once(root, _result(root, rebuilt, undo=True))
        return _moved(root, undone, actor)

    return _guarded(root, expect_head, run)


def _guarded(root: Path, head: str, run: Callable[[str], dict[str, object]]) -> dict[str, object]:
    """Run one request under the repair lock and report each refusal by its gap alone."""
    lock = local_state_root(root) / "signature-repair.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        require(bool(head), "expect_head_required")
        actor = process_actor()
        require(bool(actor), "signature_repair_actor_required")
        with FileLock(str(lock), mode=0o600, blocking=False):
            return {"required_gaps": [], "next_action": ""} | run(actor)
    except Timeout:
        gaps, verdict = ("signature_repair_in_progress",), "block"
    except ProcessExecutionError as error:
        gaps, verdict = (error.code,), "unknown"
    except (OSError, subprocess.SubprocessError) as error:
        gaps, verdict = (type(error).__name__,), "unknown"
    except ValueError as error:
        outcome = outcome_of(error)
        gaps, verdict = tuple(map(_named_alone, outcome.gaps)), outcome.verdict
    return {
        "verdict": verdict,
        "state": "partial_transition" if verdict == "unknown" else "blocked",
        "head": current_tracked_head(root),
        "previous_head": head,
        "required_gaps": list(gaps),
        "next_action": "",
    }


def _named_alone(gap: str) -> str:
    """Drop what a signer or Git printed; it may name what the rebuild removes."""
    code = gap.partition(":")[0]
    return code if code in _PRINTED else gap


def _recorded(
    root: Path, record: str, head: str
) -> tuple[Attestation | None, Attestation | None, Attestation | None]:
    """Find the attempt, the result and the rollback of the rebuild that the record names."""
    text = run_git(root, "cat-file", "blob", f"{head}:{record_path(root, record)}", check=False)
    require(text.returncode == 0, "rebuild_record_unread")
    subject = f"{REBUILD_KEY}{parse_record(text.stdout).id}"
    _selected, members = read_attestation_set(root)
    found = {(item.predicate, item.subject): item for item in members}
    return (
        found.get((ATTEMPT, subject)),
        found.get((RESULT, subject)),
        found.get((RESULT, f"{subject}{UNDONE}")),
    )


def _result(root: Path, rebuilt: Rebuilt, *, undo: bool = False) -> Attestation:
    """Issue the record of what a rebuild made, or of its rollback, with the plan that moves it."""
    plan = rebuild_plan(root, rebuilt, undo=undo)
    return repair_record(
        RESULT,
        rebuilt.coordinates,
        subject=f"{REBUILD_KEY}{rebuilt.identity}{UNDONE if undo else ''}",
        pairs=rebuilt.pairs,
        refs={ref: list(values) for ref, values in rebuilt.refs.items()},
        plan=plan.model_dump(mode="json"),
        plan_digest=plan.digest,
    )


def _require_undoable(root: Path, rebuilt: Rebuilt) -> None:
    """Every ref stands where the rebuild put it, and every peer where the apply saw it."""
    for ref, (_old, new) in rebuilt.refs.items():
        live = ref_head(root, ref) or "0" * len(new)
        require(live == new, f"rebuild_ref_left:{ref}")
    seen = cast("dict[str, dict[str, str]]", rebuilt.coordinates["peers"])
    for (peer, ref), held in _peers(root, rebuilt.olds).items():
        require(held == seen.get(peer, {}).get(ref), f"rebuild_peer_state:{ref}:{peer}")
    for item in cast("list[dict[str, str]]", rebuilt.coordinates["worktrees"]):
        new = rebuilt.refs[item["ref"]][1]
        gap = _worktree_gap(root, item, new, new)
        require(not gap, f"signature_repair_{gap}:{item['path']}")


def _peers(root: Path, olds: Mapping[str, str]) -> dict[tuple[str, str], str]:
    """Read what each declared peer holds under each declared ref; an absent one is empty."""
    remotes = topology_remotes(publication_topology(root, release_config(root)))
    held: dict[tuple[str, str], str] = {}
    for peer, remote in remotes.items():
        listing = observe_remote_namespaces(root, remote, ("refs/heads/*", "refs/tags/*"))
        require(listing.failure is None, f"rebuild_peer_unread:{peer}")
        held |= {(peer, ref): listing.refs.get(ref, "") for ref in olds}
    return held


def _written(root: Path, judged: Judged, actor: str, backup: Path, *, recover: bool) -> Attestation:
    """Keep the originals, record the attempt, write and prove the objects, record the result."""
    bound, identity = judged.bound, judged.bound.record.id
    coordinates = _coordinates(root, judged, actor, backup)
    keep_originals(root, identity, backup, bound.olds)
    subject = f"{REBUILD_KEY}{identity}"
    generation = bound.record.key.generation
    attempt = repair_record(ATTEMPT, coordinates, subject=subject, generation=generation)
    recorded = record_attestation_once(root, attempt)
    require(recorded.facts_digest == attempt.facts_digest, "signature_repair_coordinates_mismatch")
    names = write_rewrite(root, bound.history, judged.rewrite, recover=recover)
    removed = "0" * len(str(coordinates["old"]))
    refs = {
        ref: (bound.olds[ref], removed if item.disposition == "retire" else names[bound.olds[ref]])
        for ref, item in bound.record.refs.items()
        if item.disposition != "keep"
    }
    pairs = {old: new for old, new in names.items() if old in bound.history.headers}
    _require_clean(root, judged, names, [new for _old, new in refs.values() if new != removed])
    result = _result(root, Rebuilt(coordinates, pairs, refs))
    admitted_rebuild_plan(root, result, actor)
    return record_attestation_once(root, result)


def _coordinates(root: Path, judged: Judged, actor: str, backup: Path) -> dict[str, object]:
    """Bind the rebuild to its repository, record, old values, backup and clean worktrees."""
    bound, policy = judged.bound, load_branch_role_policy(root)
    old = str(judged.report["head"])
    worktrees = [
        {"path": Path(item["worktree"]).resolve().as_posix(), "ref": item["branch"]}
        for item in raw_worktree_records(root)
        if (declared := bound.record.refs.get(item.get("branch", "")))
        and declared.disposition != "keep"
    ]
    for item in worktrees:
        declared = bound.record.refs[item["ref"]].disposition
        require(declared != "retire", f"rebuild_worktree_on_retired:{item['ref']}")
        gap = _worktree_gap(root, item, bound.olds[item["ref"]], bound.olds[item["ref"]])
        require(not gap, f"signature_repair_{gap}:{item['path']}")
    peers: dict[str, dict[str, str]] = {}
    for (peer, ref), held in _peers(root, bound.olds).items():
        peers.setdefault(peer, {})[ref] = held
    policy_text = committed_file_text(root, old, binding_path("workspace"))
    return {
        "root": root.as_posix(),
        "common_dir": str(git_common_dir(root)),
        "actor": actor,
        "rebuild": bound.record.id,
        "record": judged.path,
        "record_blob": run_git(root, "rev-parse", f"{old}:{judged.path}").stdout.strip(),
        "old": old,
        "olds": bound.olds,
        "accepted_ref": f"refs/heads/{policy.accepted_branch}",
        "policy_sha256": text_sha256(policy_text),
        "backup": {
            "path": str(backup),
            "sha256": file_sha256(backup),
        },
        "worktrees": worktrees,
        "peers": peers,
    }


def _require_clean(root: Path, judged: Judged, names: dict[str, str], heads: list[str]) -> None:
    """With the key's own values: nothing rebuilt or kept holds an item or an original's ID.

    A match that the plan kept as an accident of digits stays in its text.
    """
    bound = judged.bound
    kept = [
        bound.olds[ref] for ref, item in bound.record.refs.items() if item.disposition == "keep"
    ]
    history = original_history(root, tuple(dict.fromkeys((*heads, *kept))))
    require(not occurrences(history.sightings, bound.feed), "rebuild_item_left")
    texts = [item for item in history.sightings if item.path != judged.path]
    originals = [oid for oid in names if oid in bound.history.headers]
    left = quoting(texts, originals)
    kept_as_is = {names.get(oid, oid) for oid in judged.rewrite.accidental}
    require(left <= kept_as_is, "rebuild_quote_left")
    made = {item.oid: item.text for item in history.sightings}
    typed = [item for item in bound.history.sightings if item.path and item.oid in names]
    changed = (value_types_differ(item.path, item.text, made[names[item.oid]]) for item in typed)
    require(not any(changed), "rebuild_value_type_changed")


def _moved(root: Path, result: Attestation, actor: str) -> dict[str, object]:
    """Move every ref in the recorded transaction, then bring each worktree to its new commit."""
    plan = admitted_rebuild_plan(root, result, actor)
    rebuilt, undo = recorded_rebuild(result), result.subject.endswith(UNDONE)
    effect = execute_git_effect(root, plan, issuer=actor)
    moves = git_effect_from_plan(plan).updates
    for item in cast("list[dict[str, str]]", rebuilt.coordinates["worktrees"]):
        move, branch = moves[item["ref"]], item["ref"].removeprefix("refs/heads/")
        place = (Path(item["path"]),)
        observed = sync_ref_worktrees(root, place, branch, move.desired, move.expected)
        if observed["worktree_sync"] != "synced":
            refuse(f"signature_repair_worktree_sync_failed:{item['path']}", verdict="unknown")
    head = moves[str(rebuilt.coordinates["accepted_ref"])]
    proof = f"--execute --expect-head {head.desired} --json"
    return {
        "verdict": "pass",
        "state": "undone" if undo else "rebuilt",
        "head": head.desired,
        "previous_head": head.expected,
        "rewritten": len(rebuilt.pairs),
        "attestation": effect.id,
        "next_action": f"ethos prove --root {shlex.quote(str(root))} {proof}",
    }


def _worktree_gap(root: Path, item: dict[str, str], old: str, new: str) -> str:
    return worktree_sync_gap(
        root,
        paths=(Path(item["path"]),),
        branch=item["ref"].removeprefix("refs/heads/"),
        ref_head=ref_head(root, item["ref"]),
        previous=old,
        head=new,
    )
