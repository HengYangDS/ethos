"""Execute native merge projections around the existing exact Git CAS owner."""

import hashlib
from collections.abc import Mapping
from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestation_once
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.repo.commit.creation import create_git_commit
from ethos.adapters.repo.commit.integration import commit_range_admission_report
from ethos.adapters.repo.commit.integration import peer_accepted_history
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_effect_attestation import validate_git_effect_attestation
from ethos.adapters.repo.git_effect_observation import compile_observed_git_effect
from ethos.adapters.repo.git_effects import execute_git_effect
from ethos.adapters.repo.merge.observation import MERGE_METADATA
from ethos.adapters.repo.merge.observation import MergeObservation
from ethos.adapters.repo.merge.observation import git_path
from ethos.adapters.repo.merge.observation import metadata_bytes
from ethos.adapters.repo.merge.observation import observe_merge
from ethos.adapters.repo.merge.recovery import preserve_merge
from ethos.adapters.repo.native_effect_attestation import NativeEffect
from ethos.adapters.repo.native_effect_attestation import issue_native_effect
from ethos.adapters.repo.profile import repository_identity
from ethos.contracts.outcome import refuse
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.plan import git_effect_from_plan
from ethos.contracts.semantic import Attestation
from ethos.contracts.semantic import canonical_json_digest
from ethos.contracts.value import mutable_json

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Iterable
    from pathlib import Path


def _subject(root: Path, state: str, mode: str) -> dict[str, object]:
    return {"root": str(root.resolve()), "state_digest": state, "mode": mode}


def prepared_merge(root: Path, current: MergeObservation) -> Attestation | None:
    """Select unresolved original custody without performing or authorizing recovery."""
    parents = run_git(root, "rev-list", "--parents", "-n", "1", "HEAD", observation=True)
    parents = tuple(parents.stdout.split()[1:])
    if not current.parents and len(parents) != 2:
        return None
    records = read_attestation_set(root)[1]
    completed = {
        canonical_json_digest(item.payload.body["input"]["subject"])
        for item in records
        if item.predicate == "effect:git-merge"
    }
    pending = [
        item
        for item in records
        if item.predicate == "observation:git-merge-prepared"
        and item.payload.body["subject"].get("root") == str(root.resolve())
        and item.payload.body["subject"].get("mode") == "continue"
        and item.payload.body["observation"].get("branch") == current.branch
        and canonical_json_digest(item.payload.body["subject"]) not in completed
    ]
    if not pending:
        return None
    selected = [
        item
        for item in pending
        if (
            item.payload.body["observation"]["head"] == current.head
            and tuple(item.payload.body["observation"]["parents"]) == current.parents
        )
        or parents
        == (item.payload.body["observation"]["head"], *item.payload.body["observation"]["parents"])
    ]
    if not selected:
        return None
    if len(selected) != 1:
        refuse("merge_preparation_ambiguous")
    _prepared_plan(root, selected[0], current, parents)
    return selected[0]


def _prepared_plan(
    root: Path,
    prepared: Attestation,
    current: MergeObservation,
    parents: tuple[str, ...] | None = None,
) -> TransitionPlan:
    """Validate the original plan against its custody and the already completed CAS."""
    body = prepared.payload.body
    before, request = body["observation"], body.get("request")
    if not isinstance(request, Mapping) or prepared.plan_digest is None:
        refuse("merge_outcome_unknown")
    try:
        plan = TransitionPlan.model_validate(mutable_json(body.get("plan")))
        effect = git_effect_from_plan(plan)
    except ValueError:
        refuse("merge_outcome_unknown")
    update = effect.updates.get(f"refs/heads/{before['branch']}")
    if (
        body["subject"] != _subject(root, str(body["subject"]["state_digest"]), "continue")
        or canonical_json_digest({"native": before, **request}) != body["subject"]["state_digest"]
        or plan.digest != prepared.plan_digest
        or plan.policy.get("merge_state_digest") != body["subject"]["state_digest"]
        or plan.facts.get("values", {}).get("merge_observation") != before
        or len(effect.updates) != 1
        or update is None
        or update.expected != before["head"]
        or update.desired != current.head
        or current.branch != before["branch"]
        or current.competing
        or current.untracked_digest != before["untracked_digest"]
        or current.index_digest != before["index_digest"]
        or any(
            value != before["metadata"].get(name)
            for name, value in current.metadata.items()
            if name != "ORIG_HEAD"
        )
        or run_git(root, "diff", "--quiet", check=False, observation=True).returncode
    ):
        refuse("merge_outcome_unknown")
    if parents is None:
        observed = run_git(root, "rev-list", "--parents", "-n", "1", "HEAD", observation=True)
        parents = tuple(observed.stdout.split()[1:])
    if parents != (before["head"], *before["parents"]):
        refuse("merge_outcome_unknown")
    return plan


def differing_fields(
    recorded: Mapping[str, object], current: Mapping[str, object]
) -> tuple[str, ...]:
    """Name, sorted, each field whose value differs between a recorded and a current request.

    A field present on one side only differs, whatever its value, so the list is empty exactly when
    the two requests are equal.
    """
    absent = object()
    return tuple(
        key
        for key in sorted({*recorded, *current})
        if recorded.get(key, absent) != current.get(key, absent)
    )


def refuse_stale_request(fields: Iterable[str]) -> None:
    """Refuse a request that differs from the recorded one, naming every field that differs."""
    if differing := sorted(set(fields)):
        refuse(f"merge_request_stale:{','.join(differing)}")


def recognized_merge(
    root: Path,
    state: str,
    mode: str,
    *,
    recheck: Callable[[], None],
    request_difference: Callable[[dict[str, object], dict[str, object]], Iterable[str]],
) -> dict[str, object] | None:
    """Recognize exact prior results, never interpret historical evidence as authority."""
    subject = _subject(root, state, mode)
    records = read_attestation_set(root)[1]
    for attestation in records:
        if attestation.predicate != "effect:git-merge":
            continue
        body = attestation.payload.body
        if body.get("input", {}).get("subject") == subject:
            before = cast("dict[str, object]", mutable_json(body["input"]["observation"]))
            request = cast("dict[str, object]", mutable_json(body["input"].get("request", {})))
            refuse_stale_request(request_difference(before, request))
            output = cast("dict[str, object]", mutable_json(body.get("output", {})))
            if output.get("observation") != observe_merge(root).projection():
                refuse("merge_result_stale")
            return output
    prepared = [
        item
        for item in records
        if item.predicate == "observation:git-merge-prepared"
        and item.payload.body.get("subject") == subject
    ]
    if not prepared:
        return None
    if len(prepared) != 1:
        refuse("merge_preparation_ambiguous")
    body = prepared[0].payload.body
    before = cast("dict[str, object]", mutable_json(body["observation"]))
    request = body.get("request", {})
    if mode == "continue" and not isinstance(body.get("request"), Mapping):
        refuse("merge_outcome_unknown")
    refuse_stale_request(
        request_difference(before, cast("dict[str, object]", mutable_json(request)))
    )
    recheck()
    return _recover_prepared(root, prepared[0], mode, state, recheck)


def _recover_prepared(
    root: Path, prepared: Attestation, mode: str, token: str, recheck: Callable[[], None]
) -> dict[str, object] | None:
    body = prepared.payload.body
    before = body["observation"]
    current = observe_merge(root)
    if canonical_json_digest(current.projection()) == canonical_json_digest(before):
        if mode == "continue":
            refuse("merge_outcome_unknown")
        return None
    if current.competing or current.untracked_digest != before["untracked_digest"]:
        refuse("merge_outcome_unknown")
    if mode == "continue":
        plan = _prepared_plan(root, prepared, current)
        effect = git_effect_from_plan(plan)
        recheck()
        attestation = execute_git_effect(
            root, plan, issuer=str(plan.facts["values"]["lease_generation"]["holder_ref"])
        )
        validate_git_effect_attestation(
            root, effect, attestation, issuer=attestation.verifier, plan=plan
        )
        recheck()
        _finish_metadata(root, cast("dict[str, object]", mutable_json(before)))
        result = {
            "head": current.head,
            "state": "base_merged",
            "ref_attestation": attestation.id,
            "parents": [before["head"], *before["parents"]],
        }
    elif mode == "abort" and not current.parents and current.head == before["head"]:
        # Without a post-effect acknowledgement only the exact clean rollback is provable.
        for args in (("diff", "HEAD", "--quiet"), ("diff", "--cached", "HEAD", "--quiet")):
            if run_git(root, *args, check=False, observation=True).returncode:
                refuse("merge_outcome_unknown")
        result = {"head": current.head, "state": "merge_aborted"}
    else:
        refuse("merge_outcome_unknown")
    return _record_projection(
        root,
        before=cast("dict[str, object]", mutable_json(before)),
        mode=mode,
        output=result | {"recovery": mutable_json(body["recovery"])},
        state_digest=token,
        request=cast("dict[str, object]", mutable_json(body["request"])),
    )


def _prepare(
    root: Path,
    *,
    observed: MergeObservation,
    mode: str,
    recovery: dict[str, object],
    token: str,
    request: dict[str, object],
    plan: TransitionPlan | None = None,
) -> None:
    subject = _subject(root, token, mode)
    issued = datetime.now(UTC)
    record_attestation_once(
        root,
        Attestation.issue(
            {
                "schema_version": 2,
                "predicate": "observation:git-merge-prepared",
                "verifier": "git",
                "subject": f"git-merge:{canonical_json_digest(subject)}",
                "issued_at": issued,
                "valid_from": issued,
                "valid_until": None,
                "verdict": "pass",
                "payload": {
                    "kind": "observation:native",
                    "body": {
                        "subject": subject,
                        "observation": observed.projection(),
                        "recovery": recovery,
                        "request": request,
                        **({"plan": plan.model_dump(mode="json")} if plan is not None else {}),
                    },
                },
                "relations": (),
                "advisories": (),
                "evidence_refs": (),
                "mints_authority": False,
                "commitment_digest": None,
                "facts_digest": observed.digest,
                "plan_digest": plan.digest if plan is not None else None,
                "policy_digest": None,
                "effect_digest": None,
            }
        ),
    )


def _record_projection(
    root: Path,
    *,
    before: dict[str, object],
    mode: str,
    output: dict[str, object],
    state_digest: str,
    request: dict[str, object],
) -> dict[str, object]:
    output = output | {"observation": observe_merge(root).projection()}
    subject = _subject(root, state_digest, mode)
    attestation = issue_native_effect(
        root,
        effect=NativeEffect(
            "effect:git-merge",
            f"git.merge.{mode}",
            ("git", "merge", mode),
            subject,
            {"subject": subject, "observation": before, "request": request},
            output,
        ),
        state="applied",
        commitment_digest=None,
        repository_id=repository_identity(root, tree_ref=str(output["head"])),
    )
    record_attestations(root, (attestation,))
    return output | {"attestation": attestation.model_dump(mode="json")}


def apply_merge(
    root: Path,
    observed: MergeObservation,
    *,
    mode: str,
    incoming: str,
    candidate_ref: str,
    source_head: str,
    actor: str,
    lease: dict[str, object],
    message: str,
    recheck: Callable[[], None],
    recheck_authority: Callable[[], None],
    state_digest: str,
    request: dict[str, object],
) -> dict[str, object]:
    """Perform one admitted native step and retain exact post-effect observations."""
    recheck()
    recovery = preserve_merge(root, observed) if mode in {"abort", "continue"} else {}
    if mode != "continue":
        _prepare(
            root,
            observed=observed,
            mode=mode,
            recovery=recovery,
            token=state_digest,
            request=request,
        )
    recheck()
    if mode == "continue":
        result = _continue(
            root,
            observed=observed,
            candidate_ref=candidate_ref,
            source_head=source_head,
            actor=actor,
            lease=lease,
            message=message,
            recheck=recheck,
            recheck_authority=recheck_authority,
            token=state_digest,
            recovery=recovery,
            request=request,
        )
    else:
        args = (
            ("--abort",)
            if mode == "abort"
            else ("--no-ff", "--no-commit", "--no-autostash", "--no-overwrite-ignore", incoming)
        )
        completed = run_git(root, "merge", *args, check=False)
        after = observe_merge(root)
        expected_parents = () if mode == "abort" else (incoming,)
        success = (
            after.head == observed.head
            and after.parents == expected_parents
            and after.untracked_digest == observed.untracked_digest
        )
        if not success or completed.returncode not in ({0} if mode == "abort" else {0, 1}):
            code = "merge_native_effect_unknown"
            raise ProcessExecutionError(
                code,
                reason="native_merge_postcondition_unproven",
                command=("git", "merge", *args),
                cwd=str(root),
                cause=completed.stderr.strip(),
                observation={
                    "before": observed.projection(),
                    "after": after.projection(),
                    "recovery": recovery,
                    "returncode": completed.returncode,
                },
            )
        result = {
            "head": after.head,
            "state": "merge_aborted" if mode == "abort" else "merge_pending",
            "observation": after.projection(),
        }
    return _record_projection(
        root,
        before=observed.projection(),
        mode=mode,
        output=result | {"recovery": recovery},
        state_digest=state_digest,
        request=request,
    )


def _continue(
    root: Path,
    *,
    observed: MergeObservation,
    candidate_ref: str,
    source_head: str,
    actor: str,
    lease: dict[str, object],
    message: str,
    recheck: Callable[[], None],
    recheck_authority: Callable[[], None],
    token: str,
    recovery: dict[str, object],
    request: dict[str, object],
) -> dict[str, object]:
    tree = run_git(root, "write-tree").stdout.strip()
    created = create_git_commit(
        root, tree=tree, parent=observed.head, additional_parents=observed.parents, message=message
    )
    if created.returncode:
        refuse(created.stderr.strip() or "merge_commit_creation_failed")
    desired = created.stdout.strip()
    admission = commit_range_admission_report(
        root,
        target_ref=f"refs/heads/{observed.branch}",
        proposed_head=desired,
        remote_head=observed.head,
        remote_name="",
        accepted_history=peer_accepted_history(root, observed.head),
    )
    if admission["verdict"] != "pass":
        refuse(*cast("list[str]", admission["required_gaps"]))
    recheck()
    effect = GitEffect(
        updates={
            f"refs/heads/{observed.branch}": GitRefUpdate(expected=observed.head, desired=desired)
        },
        assertions={candidate_ref: source_head} if candidate_ref else {},
    )
    plan = compile_observed_git_effect(
        root,
        None,
        effect,
        head=observed.head,
        policy={
            "operation": "lane.merge",
            "execution_branch": observed.branch,
            "merge_state_digest": token,
        },
        values={"lease_generation": lease, "merge_observation": observed.projection()},
    )
    _prepare(
        root,
        observed=observed,
        mode="continue",
        recovery=recovery,
        token=token,
        request=request,
        plan=plan,
    )
    recheck()
    attestation = execute_git_effect(root, plan, issuer=actor)
    recheck_authority()
    _finish_metadata(root, observed.projection())
    return {
        "head": desired,
        "state": "base_merged",
        "ref_attestation": attestation.id,
        "parents": [observed.head, *observed.parents],
    }


def _finish_metadata(root: Path, before: dict[str, object]) -> None:
    """Clear only still-matching merge metadata after the proven ref effect."""
    observed = observe_merge(root)
    if observed.competing or observed.untracked_digest != before["untracked_digest"]:
        refuse("merge_projection_stale")
    if observed.index_digest != before["index_digest"]:
        refuse("merge_projection_stale")
    if run_git(root, "diff", "--quiet", check=False, observation=True).returncode:
        refuse("merge_projection_stale")
    for name in MERGE_METADATA:
        if name != "ORIG_HEAD":
            raw = metadata_bytes(git_path(root, name))
            if raw is not None and hashlib.sha256(raw).hexdigest() != cast(
                "dict[str, str]", before["metadata"]
            ).get(name):
                refuse("merge_projection_stale")
    if any(name != "ORIG_HEAD" for name in observed.metadata):
        run_git(root, "merge", "--quit")
