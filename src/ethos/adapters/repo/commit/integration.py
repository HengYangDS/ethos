"""Admit exact Git integration ranges and proven history-repair replacements."""

from functools import partial
from typing import TYPE_CHECKING
from typing import cast

from ethos.adapters.repo.commit.admission import commit_policy_for_revision
from ethos.adapters.repo.commit.admission import evaluate_commit_policy
from ethos.adapters.repo.commit.admission import peel_commit
from ethos.adapters.repo.commit.admission import revision_policy_gaps
from ethos.adapters.repo.commit.path_state import committed_path_state
from ethos.adapters.repo.commit.provenance import accepted_provenance
from ethos.adapters.repo.commit.provenance import lane_creation_boundary
from ethos.adapters.repo.commit.record_markers import record_marker_gaps
from ethos.adapters.repo.commit.repaired import conserved_set
from ethos.adapters.repo.commit.repaired import repaired_peer_ref_provenance
from ethos.adapters.repo.commit.repaired import superseded_history_gaps
from ethos.adapters.repo.git import committed_file_text
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.git_object import observe_commits
from ethos.adapters.repo.git_object import zero_oid
from ethos.adapters.repo.trust_anchor.verification import verify_commit_trust
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.branch.roles import strict_branch_role_policy_from_release_text
from ethos.contracts.paradigm.declaration import binding_path
from ethos.repository.release.configuration import release_config_from_text
from ethos.repository.release.publication import publication_ref_role
from ethos.repository.release.publication import publication_topology
from ethos.repository.release.publication import publication_transport_tags
from ethos.repository.release.publication import topology_remotes

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from ethos.repository.policy.commit import CommitPolicy


def commit_range_admission_report(
    root: Path,
    *,
    target_ref: str,
    proposed_head: str,
    remote_head: str,
    remote_name: str,
    trusted_baseline: str = "",
    trusted_baseline_source: str = "",
    accepted_history: tuple[str, ...] = (),
) -> dict[str, object]:
    """Admit exact introduced objects under the trusted base and candidate policies.

    Accepted history is what a declared peer's accepted branch already holds: the branch that
    takes it introduces none of its commits.
    """
    repo = root.resolve()
    native_zero = zero_oid(repo)
    report = partial(
        _range_report,
        target_ref=target_ref,
        proposed_head=proposed_head,
        remote_head=remote_head,
        remote_name=remote_name,
        update_kind="create" if remote_head == native_zero else "existing",
    )
    if proposed_head == native_zero:
        return report(update_kind="delete", state="no_range")
    proposed_commit = peel_commit(repo, proposed_head)
    if not proposed_commit:
        return report(
            state="blocked", required_gaps=[f"commit_range_proposed_unreadable:{proposed_head}"]
        )
    baseline, baseline_ref, baseline_source, policy_ref, gap, repair, bridge_ref = _baseline(
        repo,
        target_ref=target_ref,
        proposed_commit=proposed_commit,
        remote_head=remote_head,
        remote_name=remote_name,
        trusted_baseline=trusted_baseline,
        trusted_baseline_source=trusted_baseline_source,
        native_zero=native_zero,
    )
    report = partial(
        report,
        proposed_commit=proposed_commit,
        baseline_ref=baseline_ref,
        baseline_source=baseline_source,
        policy_ref=policy_ref,
    )
    if gap:
        return report(state="blocked", required_gaps=[gap])
    report = partial(report, baseline_commit=baseline)
    admit = partial(
        _admitted_range,
        repo,
        report,
        proposed_commit=proposed_commit,
        baseline=baseline,
        policy_ref=policy_ref,
        creation=remote_head == native_zero,
        release_exclusion=_release_exclusion(
            repo,
            target_ref=target_ref,
            remote_name=remote_name,
            creation=remote_head == native_zero,
        ),
        accepted_history=accepted_history,
    )
    result = admit(repair)
    if bridge_ref and result["required_gaps"]:
        bridged = repaired_peer_ref_provenance(
            repo, ref=bridge_ref, old=baseline, new=proposed_commit
        )
        if bridged is not None:
            return admit(bridged)
    return result


def _admitted_range(
    repo: Path,
    report: partial[dict[str, object]],
    repair: dict[str, object] | None,
    *,
    proposed_commit: str,
    baseline: str,
    policy_ref: str,
    creation: bool,
    release_exclusion: str,
    accepted_history: tuple[str, ...] = (),
) -> dict[str, object]:
    """Admit the introduced objects outside the baseline and every excluded prefix.

    The excluded prefixes are a completed repair's old baseline, the history that a declared peer
    already accepted, and, for a new proposal ref, the declared remote's release branch, which the
    report names as `release_exclusion`.
    """
    report = partial(report, release_exclusion=release_exclusion)
    integration_baseline = str(repair["new"]) if repair is not None else baseline
    excluded = (baseline,) if repair is not None else ()
    revisions = _introduced_commit_revisions(
        repo,
        proposed_commit=proposed_commit,
        baseline_commit=integration_baseline,
        additional_baseline_commits=(
            *excluded,
            *((release_exclusion,) if release_exclusion else ()),
            *accepted_history,
        ),
    )
    gap = "" if revisions is not None else f"commit_range_unreadable:{baseline}:{proposed_commit}"
    superseded = (
        superseded_history_gaps(repo, proposed_commit, introduced=revisions)
        if revisions is not None
        else []
    )
    if repair is not None and repair["new"] == proposed_commit and not creation:
        if revisions is None:
            return report(state="blocked", required_gaps=[gap])
        revisions = tuple(cast("Mapping[str, str]", repair["mapping"]).values())
        return {
            **report(state="repaired_history", update_kind="repair", revisions=revisions),
            "repair_attestation": repair["attestation_id"],
            **(
                {"repair_attestations": repair["attestation_ids"]}
                if "attestation_ids" in repair
                else {}
            ),
            "signature_verification": "verified_native",
        }
    incumbent_revision = policy_ref or integration_baseline
    policies, policy_gap = _range_policies(
        repo, proposed_commit=proposed_commit, baseline_commit=incumbent_revision
    )
    if revisions is None or policies is None:
        return report(
            state="blocked", required_gaps=list(filter(None, (policy_gap, gap, *superseded)))
        )
    candidate, incumbent = policies
    conserved = conserved_set(repo, repair, baseline, proposed_commit, revisions, creation=creation)
    violations, gaps = _validate_commit_revisions(
        repo,
        revisions,
        policies=tuple(dict.fromkeys(policies)),
        verify_trust=True,
        superseded=conserved,
    )
    gaps = list(dict.fromkeys((*gaps, *superseded)))
    result = report(
        state="blocked" if gaps else "admitted",
        policy=candidate.projection(),
        revisions=revisions,
        violations=violations,
        required_gaps=gaps,
    )
    result["policy_sources"] = {
        incumbent_revision: incumbent.projection(),
        proposed_commit: candidate.projection(),
    }
    result["signature_verification"] = "required_native"
    if repair is not None:
        result.update(
            update_kind="create" if creation else "repair",
            repair_attestation=repair["attestation_id"],
            repair_replacement=repair["new"],
            integration_baseline=integration_baseline,
            **(
                {"repair_attestations": repair["attestation_ids"]}
                if "attestation_ids" in repair
                else {}
            ),
        )
    return result


def _release_exclusion(root: Path, *, target_ref: str, remote_name: str, creation: bool) -> str:
    """Peel the declared remote's release branch, whose commits a new proposal ref does not judge.

    Every baseline path of such a ref, a lane's accepted birth included, takes the same exclusion.
    An existing ref, any other target and an absent or unreadable release branch exclude nothing.
    """
    if not creation or not target_ref.startswith("refs/heads/"):
        return ""
    policy = load_branch_role_policy(root)
    if not target_ref.removeprefix("refs/heads/").startswith(policy.proposal_branch_prefix):
        return ""
    return peel_commit(root, f"refs/remotes/{remote_name}/{policy.release_branch}")


def _range_policies(
    repo: Path, *, proposed_commit: str, baseline_commit: str
) -> tuple[tuple[CommitPolicy, CommitPolicy] | None, str]:
    """Compile the candidate and incumbent policies, or name the gap that stops admission."""
    try:
        return (
            commit_policy_for_revision(repo, proposed_commit),
            commit_policy_for_revision(repo, baseline_commit),
        ), ""
    except (TypeError, ValueError) as error:
        return None, str(error).strip() or "commit_policy_invalid"


def validate_replayed_commits(
    root: Path,
    *,
    baseline_commit: str,
    proposed_commit: str,
    policy: CommitPolicy,
) -> list[str]:
    """Admit replay against its trusted baseline and explicitly selected policy."""
    policies = tuple(dict.fromkeys((commit_policy_for_revision(root, baseline_commit), policy)))
    revisions = _introduced_commit_revisions(
        root, proposed_commit=proposed_commit, baseline_commit=baseline_commit
    )
    if revisions is None:
        return [f"commit_range_unreadable:{baseline_commit}:{proposed_commit}"]
    return _validate_commit_revisions(root, revisions, policies=policies, verify_trust=True)[1]


def _validate_commit_revisions(
    root: Path,
    revisions: tuple[str, ...],
    *,
    policies: tuple[CommitPolicy, ...],
    verify_trust: bool = False,
    superseded: frozenset[str] = frozenset(),
) -> tuple[list[dict[str, object]], list[str]]:
    """Observe one exact sequence and enforce the union of its selected policies."""
    observations = tuple(zip(revisions, observe_commits(root, revisions), strict=True))
    reports = [
        (revision, evaluate_commit_policy(policy, observation, revision))
        for policy in policies
        for revision, observation in observations
    ]
    selected = tuple(
        dict.fromkeys(
            revision
            for revision, report in reports
            if verify_trust and not cast("dict[str, object]", report["signature"])["required_gaps"]
        )
    )
    trust = (
        verify_commit_trust(root, selected[0] if len(selected) == 1 else selected)
        if selected
        else {}
    )
    trust_gaps = cast("list[str]", trust.get("required_gaps", []))
    object_gaps = cast("dict[str, list[str]]", trust.get("object_required_gaps", {}))
    verified = set(selected)
    violations: list[dict[str, object]] = []
    gaps: list[str] = []
    for revision, report in reports:
        commit_gaps = revision_policy_gaps(report, superseded=revision in superseded)
        if (
            revision in verified
            and not cast("dict[str, object]", report["signature"])["required_gaps"]
        ):
            commit_gaps.extend(object_gaps.get(revision, []) if object_gaps else trust_gaps)
        subject = str(cast("dict[str, object]", report["head"]).get("subject") or "")
        if commit_gaps:
            violation: dict[str, object] = {
                "commit": revision,
                "subject": subject,
                "required_gaps": commit_gaps,
            }
            if violation not in violations:
                violations.append(violation)
            gaps.extend(gap for gap in commit_gaps if gap not in gaps)
    # A marker edit under a record root must reproduce what it replaced, under every mode.
    gaps.extend(gap for gap in record_marker_gaps(root, revisions) if gap not in gaps)
    return violations, gaps


def _baseline(
    root: Path,
    *,
    target_ref: str,
    proposed_commit: str,
    remote_head: str,
    remote_name: str,
    trusted_baseline: str,
    trusted_baseline_source: str,
    native_zero: str,
) -> tuple[str, str, str, str, str, dict[str, object] | None, str]:
    """Resolve exact history, current peer policy and completed source-ref repair together.

    An ancestral range consults repair provenance only after ordinary admission blocks,
    through the returned bridge ref; a non-ancestral range resolves it here.
    """
    creation = remote_head == native_zero
    if not trusted_baseline and target_ref.startswith("refs/tags/"):
        peer_ref, role, peer_gap = peer_publication_baseline(
            root, target_ref=target_ref, remote_name=remote_name
        )
        policy_ref = peel_commit(root, peer_ref) if peer_ref else ""
        if peer_gap or (creation and role != "object_transport"):
            return (
                "",
                peer_ref,
                "declared_remote_accepted_ref",
                policy_ref,
                peer_gap or f"commit_range_trusted_baseline_required:{target_ref}",
                None,
                "",
            )
        baseline = policy_ref if creation else peel_commit(root, remote_head)
        return (
            baseline,
            peer_ref,
            "declared_remote_accepted_ref" if creation else "remote_head",
            policy_ref,
            "" if baseline else f"commit_range_remote_unreadable:{remote_head}",
            None,
            "",
        )
    policy = load_branch_role_policy(root)
    branch = target_ref.removeprefix("refs/heads/")
    if creation:
        baseline_ref = trusted_baseline
        baseline_source = trusted_baseline_source or "explicit_trusted_baseline"
        if not baseline_ref and branch.startswith(policy.proposal_branch_prefix):
            baseline_ref = f"refs/remotes/{remote_name}/{policy.accepted_branch}"
            baseline_source = "declared_remote_accepted_ref"
        if not baseline_ref:
            return "", "", "", "", f"commit_range_trusted_baseline_required:{target_ref}", None, ""
    else:
        baseline_ref, baseline_source = remote_head, "remote_head"
    baseline = peel_commit(root, baseline_ref)
    selected_ref = baseline_ref if creation else ""
    if not baseline:
        gap = (
            f"commit_range_trusted_baseline_unreadable:{baseline_ref}"
            if creation
            else f"commit_range_remote_unreadable:{remote_head}"
        )
        return "", selected_ref, baseline_source, "", gap, None, ""
    remote_prefix = f"refs/remotes/{remote_name}/"
    repair_ref = (
        f"refs/heads/{baseline_ref.removeprefix(remote_prefix)}"
        if creation and baseline_ref.startswith(remote_prefix)
        else baseline_ref
        if creation
        else target_ref
    )
    bridge_ref = repair_ref if repair_ref.startswith("refs/heads/") else ""
    ancestral = is_ancestor(root, baseline, proposed_commit)
    repair = (
        repaired_peer_ref_provenance(root, ref=bridge_ref, old=baseline, new=proposed_commit)
        if bridge_ref and not ancestral
        else None
    )
    if creation and not ancestral and repair is None:
        proposal = branch.startswith(policy.proposal_branch_prefix) and not trusted_baseline
        birth = _accepted_lane_birth(root, proposed_commit) if proposal else ""
        if birth:
            return birth, "", "native_lane_birth_accepted_provenance", "", "", None, ""
        gap = f"commit_range_trusted_baseline_not_ancestor:{baseline}:{proposed_commit}"
    else:
        gap = ""
    return baseline, selected_ref, baseline_source, "", gap, repair, bridge_ref if ancestral else ""


def _accepted_lane_birth(root: Path, proposed_commit: str) -> str:
    """Select a historical lane's own birth only when it was an originally accepted head.

    The native lane.start effect observes where the lane began; the original
    candidate.accept provenance of that exact commit is what makes it a trusted baseline.
    """
    policy = load_branch_role_policy(root)
    try:
        birth = lane_creation_boundary(root, proposed_commit)
        accepted = birth and accepted_provenance(
            root,
            accepted_ref=f"refs/heads/{policy.accepted_branch}",
            candidate_ref=f"refs/heads/{policy.candidate_branch}",
            head=birth,
        )
    except ValueError:
        return ""
    return birth if accepted else ""


def configured_peer_remotes(root: Path, topology: Mapping[str, object]) -> list[str]:
    """Return the declared peers' Git remotes that this checkout configures."""
    configured = set(run_git(root, "remote").stdout.split())
    return [name for name in topology_remotes(topology).values() if name in configured]


def peer_accepted_refs(root: Path, lane_head: str) -> tuple[str, ...]:
    """Return each such peer's accepted-branch tracking ref, as the Lane's head declares the peers.

    The declaration and the file that it names are the ones that commit holds, so history that a
    merge brings can neither add the peer that would exempt it nor clear a gap. None unless that
    declaration reads and has no gap; a Git process that fails is not read as a declaration.
    """
    try:
        source = committed_file_text(root, lane_head, binding_path("release"))
    except UnicodeError:
        return ()
    try:
        config = release_config_from_text(source)
        accepted = strict_branch_role_policy_from_release_text(source).accepted_branch
    except ValueError:
        return ()
    topology = publication_topology(
        root, config, path_state=partial(committed_path_state, root, lane_head)
    )
    if topology.get("required_gaps"):
        return ()
    return tuple(
        f"refs/remotes/{name}/{accepted}" for name in configured_peer_remotes(root, topology)
    )


def peer_accepted_history(root: Path, lane_head: str) -> tuple[str, ...]:
    """Return the commits at those refs: history that a declared peer already accepted."""
    refs = peer_accepted_refs(root, lane_head)
    return tuple(head for ref in refs if (head := peel_commit(root, ref)))


def peer_publication_baseline(
    root: Path, *, target_ref: str, remote_name: str
) -> tuple[str, str, str]:
    """Resolve a tag's destination policy from the same peer's accepted root."""
    namespace = f"refs/remotes/{remote_name}/"
    selected = run_git(
        root,
        "symbolic-ref",
        "--quiet",
        f"{namespace}HEAD",
        check=False,
        observation=True,
    )
    root_ref = selected.stdout.strip()
    if selected.returncode or not root_ref.startswith(namespace):
        return "", "other", f"commit_range_trusted_baseline_required:{target_ref}"
    try:
        root_policy = strict_branch_role_policy_from_release_text(
            committed_file_text(root, root_ref, binding_path("release"))
        )
        if root_ref.removeprefix(namespace) not in root_policy.protected_branches:
            return "", "other", f"commit_range_peer_root_not_protected:{root_ref}"
        baseline_ref = f"{namespace}{root_policy.accepted_branch}"
        baseline = peel_commit(root, baseline_ref)
        if not baseline:
            return baseline_ref, "other", f"commit_range_trusted_baseline_unreadable:{baseline_ref}"
        policy = strict_branch_role_policy_from_release_text(
            committed_file_text(root, baseline, binding_path("release"))
        )
        if policy.accepted_branch != root_policy.accepted_branch:
            return "", "other", f"commit_range_peer_accepted_role_mismatch:{baseline_ref}"
        declaration = release_config_from_text(
            committed_file_text(root, baseline, binding_path("release"))
        )
        _, role, allowed = publication_ref_role(
            policy,
            target_ref,
            tuple(declaration.get("protected_refs", {}).get("tags", ())),
            publication_transport_tags(declaration),
        )
    except (UnicodeError, ValueError) as error:
        return root_ref, "other", f"commit_range_peer_policy_invalid:{root_ref}:{error}"
    return (
        (baseline_ref, role, "")
        if allowed
        else (baseline_ref, role, f"commit_range_trusted_baseline_required:{target_ref}")
    )


def _introduced_commit_revisions(
    root: Path,
    *,
    proposed_commit: str,
    baseline_commit: str,
    additional_baseline_commits: tuple[str, ...] = (),
) -> tuple[str, ...] | None:
    """Return oldest-first objects outside the exact admitted baseline prefixes."""
    completed = run_git(
        root,
        "rev-list",
        "--reverse",
        "--topo-order",
        proposed_commit,
        "--not",
        baseline_commit,
        *additional_baseline_commits,
        check=False,
        observation=True,
    )
    return tuple(completed.stdout.splitlines()) if completed.returncode == 0 else None


def _range_report(
    *,
    target_ref: str,
    proposed_head: str,
    remote_head: str,
    remote_name: str,
    update_kind: str,
    state: str,
    proposed_commit: str = "",
    baseline_commit: str = "",
    baseline_ref: str = "",
    baseline_source: str = "",
    release_exclusion: str = "",
    policy_ref: str = "",
    policy: dict[str, object] | None = None,
    revisions: tuple[str, ...] = (),
    violations: list[dict[str, object]] | None = None,
    required_gaps: list[str] | None = None,
) -> dict[str, object]:
    gaps = required_gaps or []
    return {
        "verdict": "block" if gaps else "pass",
        "state": state,
        "target_ref": target_ref,
        "remote_name": remote_name,
        "update_kind": update_kind,
        "proposed_head": proposed_head,
        "remote_head": remote_head,
        "proposed_commit": proposed_commit,
        "baseline_commit": baseline_commit,
        "baseline_ref": baseline_ref,
        "baseline_source": baseline_source,
        "release_exclusion": release_exclusion,
        "policy_ref": policy_ref,
        "policy": policy,
        "revisions": list(revisions),
        "checked_commit_count": len(revisions),
        "violations": violations or [],
        "required_gaps": gaps,
    }
