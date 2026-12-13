"""Select exact accepted release refs through the existing native Git transaction."""

import json
import shlex
import shutil
import subprocess
from contextlib import nullcontext
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from filelock import FileLock
from filelock import Timeout

from ethos.adapters.actor import process_actor
from ethos.adapters.actor import process_issuer
from ethos.adapters.admission.current.authority import identity_recovery
from ethos.adapters.holder_identity import holder_gaps
from ethos.adapters.mutation.accepted._selection import ReleaseSelection
from ethos.adapters.mutation.proof import proof_for_repository_transition
from ethos.adapters.mutation.proof_validation import plan_from_statement
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.commit.creation import create_signed_tag
from ethos.adapters.repo.commit.provenance import lane_creation_boundary
from ethos.adapters.repo.git import current_branch
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git_effect_attestation import records
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.git_effects import admit_git_effect
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.git_object import zero_oid
from ethos.adapters.repo.git_ref_worktrees import sync_ref_worktrees
from ethos.adapters.repo.git_ref_worktrees import worktree_index_gap
from ethos.adapters.repo.git_ref_worktrees import worktree_sync_gap
from ethos.adapters.repo.git_ref_worktrees import worktree_sync_pending
from ethos.adapters.repo.hook.observation import hook_runtime_binding
from ethos.adapters.repo.release import accepted_release_source
from ethos.adapters.repo.release import release_branch_policy
from ethos.adapters.repo.release import release_checkout_gaps
from ethos.adapters.repo.release import release_ref_subject
from ethos.adapters.repo.release import release_tag_name
from ethos.adapters.repo.release import release_tag_policy
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.repo.worktree_list import raw_worktree_records
from ethos.adapters.store.content_addressed import write_content_addressed
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.outcome import present
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.outcome import require
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.plan import git_effect_from_plan

if TYPE_CHECKING:
    from ethos.contracts.semantic import Attestation


def _release_paths(root: Path, branch: str) -> tuple[Path, ...]:
    return tuple(
        Path(record["worktree"])
        for record in raw_worktree_records(root)
        if record.get("branch") == f"refs/heads/{branch}"
    )


def _observe(
    selection: ReleaseSelection, *, apply: bool, authorized: bool, plan: TransitionPlan | None
) -> tuple[dict[str, object], Attestation, str, tuple[Path, ...], dict[str, str]]:
    """Read fresh source, proof, permission and linked-worktree preconditions."""
    root, head = selection.root, selection.head
    policy = release_branch_policy(root)
    require(head and selection.previous, "release_exact_coordinates_required")
    if policy.release_mirror == "accepted_ff" and not selection.base:
        require(
            selection.previous == head == ref_head(root, selection.ref),
            "release_mirror_requires_accepted_closeout",
        )
    require(not apply or authorized, "authorization_required")
    branch = current_branch(root) if selection.base else ""
    lease = leases_by_branch(root).get(branch, {}) if selection.base else {}
    if selection.base:
        require(not selection.identity_transition, "release_maintenance_identity_transition")
        require(
            lane_creation_boundary(root, head) == selection.base,
            "release_lane_birth_mismatch",
        )
        require(lease.get("lease_state") == "valid", "release_live_lease_required")
        actor = process_actor()
        require(actor, f"invocation_actor_missing:{branch}")
        identity_gaps = holder_gaps(lease, branch=branch, actor=actor)
        require(not identity_gaps, *identity_gaps)
    gaps = (
        release_checkout_gaps(root, head, base=selection.base)
        + hook_runtime_binding(root)["required_gaps"]
    )
    require(not gaps, *gaps)
    accepted = accepted_release_source(root, head, base=selection.base)
    proof, gaps = proof_for_repository_transition(
        root,
        head,
        attestation_id=str(plan.prior_attestations["proof"]["id"]) if plan else "",
    )
    proof = present(proof, *(gaps or ["release_source_not_proven"]))
    if selection.base:
        require(
            plan_from_statement(proof, root).facts["values"].get("lease_generation")
            == lease_generation(lease),
            "proof_lease_generation_stale",
        )
    observed = ref_head(root, selection.ref)
    require(
        observed == selection.previous
        if selection.base
        else observed in {selection.previous, head} and is_ancestor(root, selection.previous, head),
        "release_ref_prestate_stale",
    )
    paths = () if selection.base else _release_paths(root, selection.branch)
    gap = (
        ""
        if selection.base
        else worktree_sync_gap(
            root,
            paths=paths,
            branch=selection.branch,
            ref_head=observed,
            previous=selection.previous,
            head=head,
        )
    )
    if gap == "worktree_index_mismatch" and observed == head:
        # Every linked index may name either release object: one worktree's sync may have run
        # while another's has not. Only an index at a third object stays a stale binding.
        gap = worktree_index_gap(paths, selection.previous, head)
    require(not gap, "release_" + gap)
    version = release_tag_policy(root, head, selection.tag)
    return accepted, proof, observed, paths, version


def _validate_request_plan(selection: ReleaseSelection, plan: TransitionPlan) -> None:
    """Re-derive complete permitted refs; a stored plan never grants broader effects."""
    effect = git_effect_from_plan(plan)
    require(
        plan.authority.get("actor") == (process_issuer()),
        "release_request_actor_mismatch",
    )
    policy = release_branch_policy(selection.root)
    tag_oid = ""
    if selection.tag:
        tag_ref = f"refs/tags/{selection.tag}"
        update = present(effect.updates.get(tag_ref), "release_request_tag_missing")
        require(update.expected == zero_oid(selection.root), "release_request_tag_invalid")
        release_ref_subject(
            selection.root,
            ref=tag_ref,
            old=update.expected,
            new=update.desired,
            base=selection.base,
        )
        tag_oid = update.desired
    require(
        effect == selection.effect(f"refs/heads/{policy.accepted_branch}", tag_oid)
        and plan.facts.get("head") == selection.head
        and plan.policy.get("transition") == "release.promote"
        and plan.policy.get("release_branch") == selection.branch
        and plan.facts.get("values", {}).get("release_request") == selection.request(),
        "release_request_binding_invalid",
    )


def _existing_plan(selection: ReleaseSelection) -> TransitionPlan | None:
    if not selection.stored.exists():
        return None
    payload = json.loads(selection.stored.read_text(encoding="utf-8"))
    require(isinstance(payload, dict), "release_request_invalid")
    require(payload.get("request") == selection.request(), "release_request_collision")
    plan = TransitionPlan.model_validate(payload["plan"])
    _validate_request_plan(selection, plan)
    return plan


def _compile_plan(
    selection: ReleaseSelection,
    effect: GitEffect,
    accepted: dict[str, object],
    proof: Attestation,
) -> TransitionPlan:
    generation = plan_from_statement(proof, selection.root).facts["values"].get("lease_generation")
    if selection.base:
        current = leases_by_branch(selection.root).get(current_branch(selection.root), {})
        require(
            current.get("lease_state") == "valid" and generation == lease_generation(current),
            "proof_lease_generation_stale",
        )
    return compile_observed_git_effect(
        selection.root,
        None,
        effect,
        head=selection.head,
        policy={
            "operation": "release.promote",
            "release_branch": selection.branch,
            "actor": process_issuer(),
        },
        prior_attestations={
            "proof": proof.model_dump(mode="json"),
            "accepted_effect": accepted["accepted_effect"],
        },
        values={
            "release_request": selection.request(),
            "root": selection.root.as_posix(),
            **({"lease_generation": generation} if selection.base else {}),
        },
        identity_transition=selection.identity_transition,
    )


def _prepare_plan(
    selection: ReleaseSelection, accepted: dict[str, object], proof: Attestation
) -> TransitionPlan:
    """Prepare exact native objects, then persist their single existing plan carrier."""
    root = selection.root
    oid = ""
    if selection.tag:
        tag_ref = f"refs/tags/{selection.tag}"
        require(not ref_head(root, tag_ref), "release_tag_already_exists")
        oid = create_signed_tag(
            root, name=selection.tag, head=selection.head, staging=selection.signing
        )
    effect = selection.effect(str(accepted["accepted_ref"]), oid)
    plan = _compile_plan(selection, effect, accepted, proof)
    raw = (
        json.dumps(
            {"request": selection.request(), "plan": plan.model_dump(mode="json")},
            sort_keys=True,
            separators=(",", ":"),
        )
        + "\n"
    )
    write_content_addressed(selection.stored, raw.encode(), collision="release_request_collision")
    return plan


def _execute(
    selection: ReleaseSelection,
    plan: TransitionPlan,
    paths: tuple[Path, ...],
    accepted: dict[str, object],
    proof: Attestation,
) -> dict[str, object]:
    """Revalidate before CAS and retain exact pending worktree synchronization."""
    _validate_request_plan(selection, plan)
    expected = _compile_plan(selection, git_effect_from_plan(plan), accepted, proof)
    require(plan.digest == expected.digest, "release_request_evidence_stale")
    if selection.signing.exists():
        require(not selection.signing.is_symlink(), "release_request_unsafe")
        shutil.rmtree(selection.signing)
    require(current_tracked_head(selection.root) == selection.head, "release_source_stale")
    attestation = execute_git_effect(
        selection.root,
        plan,
        issuer=process_issuer(),
    )
    sync = (
        {"worktree_sync": "not_required"}
        if selection.base
        else sync_ref_worktrees(
            selection.root, paths, selection.branch, selection.head, selection.previous
        )
    )
    require(
        sync["worktree_sync"] not in {"failed", "dirty"},
        "release_worktree_sync_pending",
    )
    return {
        "attestation": attestation.model_dump(mode="json"),
        "worktree_sync": sync,
        "request": str(selection.stored),
        "tag_oid": ref_head(selection.root, f"refs/tags/{selection.tag}") if selection.tag else "",
    }


@dataclass(frozen=True)
class _ReleaseFacts:
    """The release's observed state, read once inside its lock."""

    existing: str
    tag_held: bool
    ref_moves: bool
    held: tuple[Attestation, ...]
    applies: bool


def _selection_tag(
    root: Path, head: str, previous: str, tag: str
) -> tuple[str, dict[str, object] | None]:
    """Name the tag the committed version declares, or the block when it names none."""
    if tag or not head:
        return tag, None
    try:
        return release_tag_name(root, head), None
    except (OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as error:
        return "", {
            "verdict": "block",
            "state": "blocked",
            "required_gaps": [str(error)],
            "next_action": f"ethos status --root {shlex.quote(str(root))} --json",
            "data": {"source": head, "previous": previous, "tag": ""},
        }


def _release_facts(
    selection: ReleaseSelection,
    plan: TransitionPlan | None,
    *,
    root: Path,
    head: str,
    pending: str,
    observed: str,
) -> _ReleaseFacts:
    """Read the release's facts once: a held repeat applies nothing, a dangling request resumes.

    The release is held when its ref names `head`, its tag is the admitted tag of `head`, no
    linked worktree trails it and its stored request (if any) has its Attestation; a stored
    request without one was interrupted after its ref transaction, and applying it again lets
    recovery record the effect it made.
    """
    existing = ref_head(root, f"refs/tags/{selection.tag}")
    tag_held = bool(existing) and selection.holds_tag(existing)
    ref_moves = selection.changes_ref and observed != head
    require(
        plan is not None or not existing or (tag_held and not ref_moves),
        "release_tag_already_exists",
    )
    held = records(root, plan) if plan is not None else ()
    applies = ref_moves or not tag_held or pending == "pending" or (plan is not None and not held)
    return _ReleaseFacts(existing, tag_held, ref_moves, held, applies)


def _settle(
    selection: ReleaseSelection,
    plan: TransitionPlan | None,
    *,
    apply: bool,
    applies: bool,
    held: tuple[Attestation, ...],
    paths: tuple[Path, ...],
    accepted: dict[str, object],
    proof: Attestation,
) -> dict[str, object]:
    """Apply the effect an applying release owes, or report the one a held repeat already holds."""
    if apply and applies:
        plan = plan or _prepare_plan(selection, accepted, proof)
        return _execute(selection, plan, paths, accepted, proof)
    if held:
        return {"attestation": held[0].model_dump(mode="json")}
    return {}


def _preview_effect(
    selection: ReleaseSelection,
    plan: TransitionPlan | None,
    accepted: dict[str, object],
    proof: Attestation,
    *,
    root: Path,
) -> dict[str, object]:
    """Admit the stored plan or the branch move a new request will make, and describe it.

    The tag a new request will sign has no object yet, so `_prepare_plan` adds it at apply.
    """
    preview = plan or _compile_plan(
        selection,
        selection.effect(str(accepted["accepted_ref"]), include_tag=False),
        accepted,
        proof,
    )
    admit_git_effect(root, preview)
    return {
        "transition_plan": preview.model_dump(mode="json"),
        "preview_scope": "branch-and-existing-effects" if plan else "branch-only",
    }


# The word a passing release reports, by whether an effect applies and whether it was applied; a
# selection with nothing to apply reports `unchanged` either way.
_RELEASE_STATE = {(True, True): "released", (True, False): "ready_to_release"}


def promote_release(
    root: Path,
    *,
    head: str,
    previous: str,
    tag: str = "",
    apply: bool = False,
    authorized: bool = False,
    identity_transition: bool = False,
    base: str = "",
) -> dict[str, object]:
    """Select an independent release or tag already aligned accepted-mirror content."""
    # The committed version names the tag; a supplied one only asserts it. A head that names no
    # version blocks here with its own gap, before any request or effect exists.
    tag, blocked = _selection_tag(root, head, previous, tag)
    if blocked is not None:
        return blocked
    selection = ReleaseSelection(
        root,
        head,
        previous,
        tag,
        load_branch_role_policy(root).release_branch,
        identity_transition=identity_transition,
        base=base,
    )
    data: dict[str, object] = {"source": head, "previous": previous, "tag": tag}
    # `reserves_update` decides the lock; once the release ref is read, `applies` decides the
    # effect and the word the result reports. A held repeat applies nothing, but a linked
    # worktree whose index still trails `head` is work an interrupted release never finished.
    applies = selection.reserves_update
    try:
        require(
            all(
                not path.is_symlink()
                for path in (
                    selection.stored,
                    selection.stored.parent,
                    selection.stored.parent.parent,
                )
            ),
            "release_request_unsafe",
        )
        lock = nullcontext()
        if apply and authorized and applies:
            lock_path = selection.stored.parent / ".lock"
            lock_path.parent.mkdir(parents=True, exist_ok=True)
            lock = FileLock(lock_path, mode=0o600, blocking=False, preserve_lock_file=True)
        with lock:
            plan = _existing_plan(selection)
            accepted, proof, observed, paths, version = _observe(
                selection, apply=apply, authorized=authorized, plan=plan
            )
            pending = worktree_sync_pending(paths, head) if selection.changes_ref else ""
            require(
                pending != "worktree_status_unreadable",
                "release_worktree_status_unreadable",
            )
            # Each fact is read once; `_release_facts` holds what "held" means for a release.
            facts = _release_facts(
                selection, plan, root=root, head=head, pending=pending, observed=observed
            )
            applies = facts.applies
            data.update(
                accepted=accepted,
                version=version,
                release_ref=selection.ref,
                observed=observed,
            )
            # A preview admits the stored plan, or the branch move a new request will make.
            if not apply and applies and (plan is not None or selection.changes_ref):
                data.update(_preview_effect(selection, plan, accepted, proof, root=root))
            data.update(
                _settle(
                    selection,
                    plan,
                    apply=apply,
                    applies=applies,
                    held=facts.held,
                    paths=paths,
                    accepted=accepted,
                    proof=proof,
                )
            )
    except (
        OSError,
        KeyError,
        TypeError,
        ValueError,
        subprocess.SubprocessError,
        Timeout,
    ) as error:
        data["request"] = str(selection.stored) if selection.stored.exists() else ""
        if isinstance(error, ProcessExecutionError):
            data["process_failure"] = error.evidence()
        unknown = (
            isinstance(error, (OSError, subprocess.SubprocessError))
            or (
                isinstance(error, ProcessExecutionError)
                and error.observation.get("outcome") != "unchanged"
            )
            or str(error).startswith("git_effect_partial_effect_")
            or str(error)
            in {
                "release_tag_signing_outcome_unknown",
                "release_worktree_sync_pending",
            }
        )
        waiting = isinstance(error, Timeout)
        return {
            "verdict": "unknown" if unknown and not waiting else "block",
            "state": "waiting" if waiting else "partial_transition" if unknown else "blocked",
            "required_gaps": ["release_in_progress"] if waiting else list(refused_gaps(error)),
            "next_action": _refusal_action(root, selection, error, retry=unknown or waiting),
            "data": data,
        }
    state = _RELEASE_STATE.get((applies, apply), "unchanged")
    return {
        "verdict": "pass",
        "state": state,
        "required_gaps": [],
        "next_action": selection.command() if state == "ready_to_release" else "",
        "data": data,
    }


def _refusal_action(
    root: Path, selection: ReleaseSelection, error: BaseException, *, retry: bool
) -> str:
    """Return the one step after a refused release.

    A closeout or a signing outcome names its own repair, and a waiting or unknown release the
    release again. A refusal that says who may write the release lane names the step every lane
    write names for it; any other names the repository's status.
    """
    if str(error) == "release_mirror_requires_accepted_closeout":
        return f"ethos land --closeout --root {shlex.quote(str(root))} --json"
    if str(error) == "release_tag_signing_outcome_unknown":
        return shlex.join(
            ("git", "--git-dir", str(selection.signing), "fsck", "--no-reflogs", "--unreachable")
        )
    if retry:
        return selection.command()
    status = f"ethos status --root {shlex.quote(str(root))} --json"
    return identity_recovery(root, refused_gaps(error)) or status
