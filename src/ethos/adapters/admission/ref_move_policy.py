"""Strict policy resolution for protected and legacy ref transitions."""

from typing import TYPE_CHECKING
from typing import Literal
from typing import cast

from ethos.adapters.actor import process_actor
from ethos.adapters.admission.ref_intent import claim_ref_intent
from ethos.adapters.admission.role_rename import legacy_role_ref_protected
from ethos.adapters.mutation.proof_admission import proof_attestation
from ethos.adapters.repo.attestation_lifetime import REBUILD_KEY
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.commit.accepted_restore import RESTORE
from ethos.adapters.repo.commit.accepted_restore import validate_restore_result
from ethos.adapters.repo.commit.conservation import accepted_contribution
from ethos.adapters.repo.commit.rebuild.verification import admitted_rebuild_plan
from ethos.adapters.repo.commit.signature import validate_signature_result
from ethos.adapters.repo.git import committed_file_text
from ethos.adapters.repo.git import git_stdout
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import equivalent_commit_identity
from ethos.adapters.repo.invocation_facts import invocation_fact
from ethos.adapters.repo.profile import load_committed_repository_profile
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.branch.roles import RELEASE_MIRROR_ACCEPTED_FF
from ethos.contracts.branch.roles import BranchRolePolicy
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.branch.roles import strict_branch_role_policy_from_release_text
from ethos.contracts.paradigm.declaration import binding_path
from ethos.contracts.plan import GitRefUpdate
from ethos.contracts.plan import git_effect_from_plan
from ethos.contracts.verdict import report_verdict

if TYPE_CHECKING:
    from pathlib import Path

_ZERO_OIDS = {"0" * 40, "0" * 64}


def signature_repair_ref_report(
    root: Path, ref_name: str, old: str, new: str, *, phase: str = "prepared"
) -> dict[str, object] | None:
    """Admit only a recorded exact signature-repair effect, including compensation."""
    intent = claim_ref_intent(
        root=root,
        ref_name=ref_name,
        update=GitRefUpdate(expected=old, desired=new),
        operation="commit.identity-replace",
        phase=cast("Literal['prepared', 'committed', 'aborted']", phase),
    )
    if intent.get("operation") != "commit.identity-replace":
        return None
    gaps = [str(intent["gap"])] if intent.get("gap") else []
    if not gaps:
        try:
            gaps.extend(_signature_repair_evidence_gaps(root, ref_name, old, new, intent))
        except (KeyError, TypeError, ValueError) as error:
            gaps.append(str(error))
    return {
        "verdict": "block" if gaps else "pass",
        "state": "blocked" if gaps else "admitted",
        "hook": "reference-transaction",
        "ref": ref_name,
        "phase": phase,
        "decision": {"action": "block" if gaps else "allow", "reason": "signature_repair_effect"},
        "required_gaps": gaps,
    }


def _signature_repair_evidence_gaps(
    root: Path, ref_name: str, old: str, new: str, intent: dict[str, object]
) -> list[str]:
    _, attestations = read_attestation_set(root)
    selected = [
        item
        for item in attestations
        if item.predicate == "effect:commit-signature" and item.plan_digest == intent["plan_digest"]
    ]
    if len(selected) != 1:
        message = "signature_repair_effect_evidence_missing"
        raise ValueError(message)
    result = selected[0]
    actor = process_actor()
    plan = (
        invocation_fact(
            ("rebuild-plan", root.as_posix(), result.id),
            lambda: admitted_rebuild_plan(root, result, actor),
        )
        if result.subject.startswith(REBUILD_KEY)
        else validate_signature_result(root, result, actor)
    )
    update = git_effect_from_plan(plan).updates.get(ref_name)
    if update is None or (old, new) not in {
        (update.expected, update.desired),
        (update.desired, update.expected),
    }:
        message = "signature_repair_effect_binding_invalid"
        raise ValueError(message)
    return []


def accepted_restore_ref_report(
    root: Path, ref_name: str, old: str, new: str, *, phase: str = "prepared"
) -> dict[str, object] | None:
    """Admit only a recorded exact accepted-restore effect, including compensation."""
    intent = claim_ref_intent(
        root=root,
        ref_name=ref_name,
        update=GitRefUpdate(expected=old, desired=new),
        operation="accepted.restore",
        phase=cast("Literal['prepared', 'committed', 'aborted']", phase),
    )
    if intent.get("operation") != "accepted.restore":
        return None
    gaps = [str(intent["gap"])] if intent.get("gap") else []
    if not gaps:
        try:
            gaps.extend(_accepted_restore_evidence_gaps(root, ref_name, old, new, intent))
        except (KeyError, TypeError, ValueError) as error:
            gaps.append(str(error))
    return {
        "verdict": "block" if gaps else "pass",
        "state": "blocked" if gaps else "admitted",
        "hook": "reference-transaction",
        "ref": ref_name,
        "phase": phase,
        "decision": {"action": "block" if gaps else "allow", "reason": "accepted_restore_effect"},
        "required_gaps": gaps,
    }


def _accepted_restore_evidence_gaps(
    root: Path, ref_name: str, old: str, new: str, intent: dict[str, object]
) -> list[str]:
    _, attestations = read_attestation_set(root)
    selected = [
        item
        for item in attestations
        if item.predicate == RESTORE and item.plan_digest == intent["plan_digest"]
    ]
    if len(selected) != 1:
        message = "accepted_restore_effect_evidence_missing"
        raise ValueError(message)
    plan = validate_restore_result(root, selected[0], process_actor())
    update = git_effect_from_plan(plan).updates.get(ref_name)
    if update is not None and (old, new) == (update.expected, update.desired):
        return []
    # The executor's compensation is the only reversal, and only before its effect is recorded.
    recorded = any(
        item.predicate == "effect:git-ref-update" and item.plan_digest == plan.digest
        for item in attestations
    )
    if update is not None and (old, new) == (update.desired, update.expected) and not recorded:
        return []
    message = "accepted_restore_effect_binding_invalid"
    raise ValueError(message)


def ref_transition_operation(
    repo: Path, policy: BranchRolePolicy, ref_name: str, old_value: str, new_value: str
) -> str:
    """Select the semantic operation from declared roles and exact ref movement."""
    branch = ref_name.removeprefix("refs/heads/")
    mirror = branch == policy.release_branch and policy.release_mirror == RELEASE_MIRROR_ACCEPTED_FF
    return (
        "release.tag"
        if ref_name.startswith("refs/tags/")
        else "release.promote"
        if branch == policy.release_branch and not mirror
        else "release.mirror"
        if mirror
        else "candidate.accept"
        if branch == policy.accepted_branch
        else "candidate.bootstrap"
        if branch == policy.candidate_branch and old_value in _ZERO_OIDS
        else "candidate.refresh"
        if branch == policy.candidate_branch
        and is_ancestor(repo, new_value, policy.accepted_branch)
        else "candidate.integrate"
        if branch == policy.candidate_branch
        else "lane.retire"
        if ref_name.startswith("refs/heads/")
        and policy.is_topic_branch(branch)
        and new_value in _ZERO_OIDS
        else "lane.import"
        if branch.startswith(policy.work_branch_prefix) and old_value in _ZERO_OIDS
        else ""
    )


def candidate_destination_gaps(
    repo: Path, ref: str, update: GitRefUpdate, *, policy: BranchRolePolicy
) -> list[str]:
    """Admit the exact candidate destination, including a mechanically reversed CAS."""
    if ref != f"refs/heads/{policy.candidate_branch}":
        return ["candidate_ref_role_mismatch"]
    if is_ancestor(repo, update.desired, policy.accepted_branch):
        return []
    operation = ref_transition_operation(repo, policy, ref, update.expected, update.desired)
    if operation != "candidate.integrate":
        return ["candidate_ref_operation_mismatch"]
    _proof, gaps = proof_attestation(
        repo,
        update.desired,
        repository_transition=True,
        store=local_state_root(repo),
    )
    if gaps == ["proof_acceptance_purpose_mismatch"]:
        _proof, gaps = proof_attestation(
            repo,
            update.desired,
            repository_transition=True,
            store=local_state_root(repo),
            acceptance_purpose="local-source",
        )
    return gaps


def accepted_advance_gaps(
    repo: Path,
    policy: BranchRolePolicy,
    *,
    old_value: str,
    new_value: str,
) -> list[str]:
    """Return candidate-head and fast-forward gaps for an accepted advance."""
    candidate = policy.candidate_branch
    identity_replacement = equivalent_commit_identity(repo, old_value, new_value)
    contained = is_ancestor(repo, new_value, candidate)
    candidate_head = git_stdout(repo, "rev-parse", "--verify", "--quiet", candidate)
    gaps = (
        []
        if new_value == candidate_head and (identity_replacement or contained)
        else ["accepted_ref_move_not_candidate_head"]
        if contained
        else ["accepted_advance_not_candidate_validated"]
    )
    if (
        not identity_replacement
        and old_value not in _ZERO_OIDS
        and not is_ancestor(repo, old_value, new_value)
    ):
        gaps.append("accepted_ref_move_not_fast_forward")
    return gaps


def first_accepted_branch(
    repo: Path, policy: BranchRolePolicy, ref_name: str, old_value: str, head: str
) -> bool:
    """Whether a move creates the accepted branch at the release head, as the adopted baseline.

    Only a move from a zero old value is asked, and Git sends one for a forced move of a branch
    that exists as well, so the branch's absence is read from the ref store. The asking checkout
    is clean at the release head, no candidate branch exists, the head's own tree carries a
    release binding that parses or none and a valid profile, and every remote fetches all
    branches by Git's default refspec and has shown none of this name. What cannot be read
    refuses.
    """
    name = f"refs/heads/{policy.accepted_branch}"
    return (
        ref_name == name
        and old_value in _ZERO_OIDS
        and _absent(repo, name)
        and _absent(repo, f"refs/heads/{policy.candidate_branch}")
        and _checkout_clean_at_release_head(repo, policy, head)
        and (_strict_ref_policy(repo, head) or _unbound_policy(repo, head)) is not None
        and _remotes_have_not_shown(repo, policy.accepted_branch)
    )


def _absent(repo: Path, name: str) -> bool:
    """Whether the ref store holds no entry `name`; an entry it cannot resolve is not absent."""
    return run_git(repo, "show-ref", "--exists", name, check=False).returncode == 2


def _checkout_clean_at_release_head(repo: Path, policy: BranchRolePolicy, head: str) -> bool:
    def commit(name: str) -> str:
        return git_stdout(repo, "rev-parse", "--verify", "--quiet", f"{name}^{{commit}}")

    if not head == commit(f"refs/heads/{policy.release_branch}") == commit("HEAD"):
        return False
    status = run_git(repo, "status", "--porcelain", "--untracked-files=all", check=False)
    return not status.returncode and not status.stdout.strip()


def _remotes_have_not_shown(repo: Path, branch: str) -> bool:
    """Every remote fetches all branches by Git's default refspec and tracks none named `branch`."""
    remotes = run_git(repo, "remote", check=False)
    return not remotes.returncode and all(
        run_git(repo, "config", "-z", "--get-all", f"remote.{remote}.fetch", check=False).stdout
        == f"+refs/heads/*:refs/remotes/{remote}/*\0"
        and _absent(repo, f"refs/remotes/{remote}/{branch}")
        for remote in remotes.stdout.split()
    )


def first_accepted_branch_step(repo: Path, head: str) -> str:
    """The instruction that creates the accepted branch at `head`; empty where it is refused.

    The policy is resolved as the hook resolves it for that creation, so the step is named only
    where the hook admits it.
    """
    accepted = f"refs/heads/{BranchRolePolicy().accepted_branch}"
    try:
        policy = resolve_ref_move_policy(repo, accepted, "0" * len(head), head, claim=False)
    except TypeError, ValueError:
        return ""
    if not first_accepted_branch(repo, policy, accepted, "0" * len(head), head):
        return ""
    fetched = "fetch every remote, then " if git_stdout(repo, "remote") else ""
    return (
        f"{fetched}create the accepted branch at the release head as an adopted baseline: "
        f"git switch -c {policy.accepted_branch} {policy.release_branch}"
    )


def prepared_ref_intent_gaps(
    *,
    repo: Path,
    ref_name: str,
    update: GitRefUpdate,
    operation: str,
    missing_gap: str,
) -> list[str]:
    intent = claim_ref_intent(
        root=repo,
        ref_name=ref_name,
        update=update,
        operation=operation,
        phase="prepared",
    )
    gap = str(intent["gap"] or "")
    return [missing_gap if gap == "ref_intent_missing" else gap] if gap else []


def resolve_ref_move_policy(
    repo: Path, ref_name: str, old_value: str, new_value: str, *, claim: bool = True
) -> BranchRolePolicy:
    """Resolve the strict policy that governs one ref transition.

    The incumbent strict policy remains authoritative. When it predates the
    current schema, the promoted strict policy performs the one-control
    bootstrap. No legacy policy parser participates in admission. Without
    `claim`, an absorbed-ref retirement's intent is assumed rather than claimed,
    so a preview reads the same resolution that the prepared hook applies.
    """
    branch = ref_name.removeprefix("refs/heads/")
    policy = _strict_ref_policy(repo, old_value)
    if policy is None:
        policy = _strict_ref_policy(repo, new_value)
    if policy is None:
        for revision in (old_value, new_value):
            if revision not in _ZERO_OIDS:
                profile = load_committed_repository_profile(repo, revision)
                if profile.state == "valid" and profile.declaration is not None:
                    policy = BranchRolePolicy()
                    break
    if policy is None:
        policy = _absorbed_ref_transition_policy(repo, branch, old_value, new_value, claim=claim)
    if policy is None:
        message = "ref_move_policy_unavailable"
        raise ValueError(message)
    if branch != policy.release_branch:
        return policy
    accepted_head = git_stdout(repo, "rev-parse", policy.accepted_branch)
    accepted_policy = _strict_ref_policy(repo, accepted_head)
    if accepted_policy is None:
        return policy
    return (
        accepted_policy if accepted_policy.release_mirror == RELEASE_MIRROR_ACCEPTED_FF else policy
    )


def _absorbed_ref_transition_policy(
    repo: Path, branch: str, old_value: str, new_value: str, *, claim: bool
) -> BranchRolePolicy | None:
    """Resolve accepted policy for exact retirement of an older local topic.

    The accepted head's committed release binding governs when it carries a strict policy.
    A repository adopted before that binding exists carries no release binding and a valid
    repository profile at its accepted head, and the paradigm's default policy governs. A
    release binding that is there and cannot be honored, or no valid profile, keeps the
    deletion refused.
    """
    deleting = new_value in _ZERO_OIDS and old_value not in _ZERO_OIDS
    compensating = old_value in _ZERO_OIDS and new_value not in _ZERO_OIDS
    if not (deleting or compensating):
        return None
    current_policy = load_branch_role_policy(repo)
    accepted_head = git_stdout(repo, "rev-parse", current_policy.accepted_branch)
    accepted_policy = _strict_ref_policy(repo, accepted_head) or _unbound_policy(
        repo, accepted_head
    )
    if (
        accepted_policy is None
        or git_stdout(repo, "rev-parse", "HEAD") != accepted_head
        or not accepted_policy.is_topic_branch(branch)
        or (
            compensating
            and report_verdict(accepted_contribution(repo, new_value, accepted_head)) != "pass"
        )
    ):
        return None
    if not claim:
        return accepted_policy
    intent = claim_ref_intent(
        root=repo,
        ref_name=f"refs/heads/{branch}",
        update=GitRefUpdate(expected=old_value, desired=new_value),
        operation="lane.retire" if deleting else "lane.retire.compensate",
        phase="prepared",
    )
    return accepted_policy if intent.get("present") and not intent.get("gap") else None


def prepared_deletion_gaps(repo: Path, ref_name: str, old_value: str) -> list[str]:
    """Name the prepared hook's refusal of deleting one ref, before the deletion's intent exists.

    The hook protects a legacy role ref until its rename, then requires a strict policy that
    governs the deletion. Both read committed declarations and current refs through the hook's
    own predicates; only the hook claims the recorded intent.
    """
    zero = "0" * len(old_value)
    if legacy_role_ref_protected(repo, ref_name, old_value, zero):
        return ["legacy_role_ref_protected"]
    try:
        resolve_ref_move_policy(repo, ref_name, old_value, zero, claim=False)
    except TypeError, ValueError:
        return ["ref_move_policy_unavailable"]
    return []


def _unbound_policy(repo: Path, accepted_head: str) -> BranchRolePolicy | None:
    """The paradigm's default policy for an accepted head adopted before its release binding.

    Such a head carries no release binding and a valid repository profile. A binding that is
    there and cannot be honored, or a tree that cannot be listed, selects nothing.
    """
    if not accepted_head:
        return None
    listed = run_git(repo, "ls-tree", accepted_head, "--", binding_path("release"), check=False)
    if listed.returncode or listed.stdout.strip():
        return None
    profile = load_committed_repository_profile(repo, accepted_head)
    valid = profile.state == "valid" and profile.declaration is not None
    return BranchRolePolicy() if valid else None


def _strict_ref_policy(repo: Path, revision: str) -> BranchRolePolicy | None:
    if revision in _ZERO_OIDS:
        return None
    try:
        release = committed_file_text(repo, revision, binding_path("release"))
        return strict_branch_role_policy_from_release_text(release) if release else None
    except TypeError, ValueError:
        return None
