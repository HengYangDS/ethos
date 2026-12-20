"""Observe publication admission and report local readiness without remote effects."""

from dataclasses import dataclass
from typing import TYPE_CHECKING
from typing import cast

import ethos.adapters.repo.git as git
import ethos.adapters.repo.git_remote as git_remote
from ethos.adapters.admission.evidence.external import independent_verification_admission_report
from ethos.adapters.admission.evidence.external import independent_verification_request
from ethos.adapters.admission.publication import publication_proof_admission
from ethos.adapters.mutation.decision import admission_decision
from ethos.adapters.mutation.decision import evaluate_mutation
from ethos.adapters.mutation.decision import mutation_envelope
from ethos.adapters.mutation.proof_admission import unavailable_proof_admission
from ethos.adapters.repo.commit.integration import peer_publication_baseline
from ethos.adapters.repo.release_publication import release_publication_selection
from ethos.adapters.repo.status.workspace import workspace_status
from ethos.application.land.closeout import repository_audit_after_admission
from ethos.application.publication.fallback import fallback_projection
from ethos.contracts.admission import DecisionBasis
from ethos.contracts.admission import MutationSubject
from ethos.contracts.branch.roles import BranchRolePolicy
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.verdict import Verdict
from ethos.contracts.verdict import reduce_verdicts
from ethos.contracts.verdict import report_verdict
from ethos.normalization.coercion import string_sequence
from ethos.repository.context import repository_context
from ethos.repository.release.configuration import release_config
from ethos.repository.release.configuration import release_ref_policy
from ethos.repository.release.publication import publication_proof_selection
from ethos.repository.release.publication import publication_ref_admission
from ethos.repository.release.publication import publication_target_ref_for_source
from ethos.repository.release.publication import publication_topology
from ethos.repository.release.publication import select_publication_peers
from ethos.repository.release.publication import topology_remotes
from ethos.result import EthosResult

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


def publication_readiness(
    *, branch: str, head: str, local_ok: bool, policy: BranchRolePolicy, **options: object
) -> dict[str, object]:
    """Assemble local readiness and independent no-push remote observations."""
    local_ci_fallback = options.get("local_ci_fallback")
    topology = options.get("topology")
    remote_observations = options.get("remote_observations")
    observations = {key: _object(value) for key, value in _object(remote_observations).items()}
    fallback = local_ci_fallback if isinstance(local_ci_fallback, dict) else fallback_projection({})
    available = [
        item
        for item in observations.values()
        if _object(item.get("availability")).get("available") is True
    ]
    synchronized = bool(observations) and all(
        _object(item.get("sync")).get("state") == "synchronized" for item in observations.values()
    )
    state = (
        "local_only"
        if not observations
        else "synchronized"
        if synchronized
        else "targets_available"
        if len(available) == len(observations) and len(observations) > 1
        else "target_available"
        if available
        else "deferred"
    )
    ref = publication_target_ref_for_source(policy, branch)
    probe_action = "select an admitted publication target ref"
    if ref:
        probe_action = f"ethos publish --ref {ref} --probe-remote --expect-head {head} --json"
    action = (
        probe_action
        if any(
            _object(item.get("availability")).get("state") == "not_probed"
            for item in observations.values()
        )
        else "remote tracking ref is synchronized; no push was performed"
        if synchronized
        else probe_action
        if available
        else str(fallback.get("next_action") or probe_action)
    )
    return {
        "mode": "local_readiness",
        "source_branch": branch,
        "source_role": policy.role_for_branch(branch),
        "remote_push": "not_performed",
        "remote_state": state,
        "remote_topology": topology if isinstance(topology, dict) else {"state": "unspecified"},
        "remote_observations": observations,
        "fallback_evidence": fallback,
        "required_gaps": [] if local_ok else ["local_publish_readiness_blocked"],
        "next_action": action if local_ok else "resolve local publish readiness gaps",
    }


def _object(value: object) -> dict[str, object]:
    """Return a JSON-object mapping or an empty observation."""
    return cast("dict[str, object]", value) if isinstance(value, dict) else {}


@dataclass(frozen=True, slots=True, kw_only=True)
class PublicationContext:
    """Invocation-local observed publication inputs; never an authorization receipt."""

    root: Path
    governance: dict[str, object]
    head: str
    proof_head: str
    branch: str
    role_policy: BranchRolePolicy
    topology: dict[str, object]
    remotes: dict[str, str]
    release_tags: tuple[str, ...]
    ref_admissions: dict[str, dict[str, object]]
    proof_admission: dict[str, object]
    audit: dict[str, object]
    independent_verification: dict[str, object]
    release_policy: dict[str, object]
    required_gaps: tuple[str, ...]
    verdict: Verdict


def _publish_expected_state(
    context: PublicationContext,
    *,
    remote_observations: Mapping[str, object],
    ref_admissions: Mapping[str, object],
) -> dict[str, object]:
    """Bind no-push observations to the policy-derived destination."""
    observations = {key: _object(value) for key, value in remote_observations.items()}
    targets = [
        {
            "id": key,
            "remote": str(_object(data.get("availability")).get("remote") or ""),
            "availability_state": str(
                _object(data.get("availability")).get("state") or "not_probed"
            ),
            "sync_state": str(_object(data.get("sync")).get("state") or "not_checked"),
            "observed_remote_ref": str(_object(data.get("sync")).get("remote_ref") or ""),
            "observed_remote_head": str(_object(data.get("sync")).get("remote_head") or ""),
        }
        for key, data in observations.items()
    ]
    return {
        "root": context.root.resolve().as_posix(),
        "source_ref": f"refs/heads/{context.branch}",
        "source_head": context.head,
        "target_ref": publication_target_ref_for_source(context.role_policy, context.branch),
        "remote_targets": targets,
        "ref_admissions": dict(ref_admissions),
    }


def _remote_observations(
    *, repo: Path, branch: str, remotes: Mapping[str, str], probe_remote: bool
) -> dict[str, dict[str, object]]:
    """Read declared remote targets independently without pushing."""
    availability = git_remote.remote_availability if probe_remote else None
    availability = availability or git_remote.remote_availability_not_probed
    return {
        key: {
            "availability": availability(repo, remote),
            "sync": git.remote_tracking_sync(repo, branch, remote),
        }
        for key, remote in remotes.items()
    }


def observe_publication(
    repo: Path,
    *,
    apply: bool,
    authorized: bool,
    expect_head: str | None,
    target_refs: tuple[str, ...],
    peer_ids: tuple[str, ...] = (),
    retire: bool = False,
) -> PublicationContext:
    """Observe local admission once for readiness or exact remote publication."""
    governance = repository_context(repo)
    current_head = git.current_head(repo)
    decision = evaluate_mutation(
        command="publish",
        apply=apply,
        authorized=authorized,
        expect_head=expect_head,
        root=repo,
        current_head=current_head,
    )
    independent_verification = independent_verification_admission_report(
        root=repo,
        action="publish",
        request=independent_verification_request(root=repo, action="publish"),
    )
    branch = (status_payload := workspace_status(repo, include_foreign_path_scope=False))["branch"]
    policy = load_branch_role_policy(repo)
    config = release_config(repo)
    remote_topology = publication_topology(repo, config)
    configured_remotes = topology_remotes(remote_topology)
    release_tags = tuple(string_sequence(_object(config.get("protected_refs")).get("tags")))
    ref_admissions = {
        ref: publication_ref_admission(
            remote_topology,
            policy=policy,
            target_ref=ref,
            release_tags=release_tags,
            remote_name=next(iter(configured_remotes.values()), ""),
            retire=retire,
        )
        for ref in target_refs
    }
    selected_remotes, _ = select_publication_peers(configured_remotes, peer_ids)
    for ref, admission in ref_admissions.items():
        if not ref.startswith("refs/tags/") or not selected_remotes:
            continue
        peer_roles = tuple(
            peer_publication_baseline(repo, target_ref=ref, remote_name=remote)[1]
            for remote in selected_remotes.values()
        )
        role = (
            "object_transport"
            if all(role == "object_transport" for role in peer_roles)
            else "release_publication"
            if "release_publication" in peer_roles or admission["role"] == "release_publication"
            else "other"
        )
        admission.update(role=role, proof_selection=publication_proof_selection(role))
        if role == "object_transport":
            admission["remote_mutation_allowed"] = not remote_topology.get("required_gaps")
    target_roles = tuple(str(item.get("role") or "other") for item in ref_admissions.values())
    review_only = bool(ref_admissions) and all(
        item["proof_selection"] == "review_object" for item in ref_admissions.values()
    )
    audit = (
        {"verdict": "pass", "state": "review_object", "required_gaps": []}
        if review_only
        else repository_audit_after_admission(repo, decision)
    )
    proof_head, qualification = (
        release_publication_selection(repo, target_refs, current_head)
        if target_roles and all(role == "release_publication" for role in target_roles)
        else (current_head, None)
    )
    proof_admission = (
        publication_proof_admission(
            repo,
            proof_head,
            target_roles or (str(status_payload["role"]),),
            qualification=qualification,
        )
        if decision.verdict != "block"
        else unavailable_proof_admission()
    )
    # The product's release tag also owes its release policy; any other target passes it.
    release_policy = release_ref_policy(repo, target_roles)
    gaps = tuple(
        dict.fromkeys(
            (
                *string_sequence(audit.get("required_gaps")),
                *decision.required_gaps,
                *string_sequence(independent_verification.get("required_gaps")),
                *string_sequence(proof_admission.get("required_gaps")),
                *string_sequence(remote_topology.get("required_gaps")),
                *string_sequence(release_policy["required_gaps"]),
            )
        )
    )
    local_verdict = reduce_verdicts(
        decision.verdict,
        report_verdict(audit),
        report_verdict(independent_verification),
        required_gaps=gaps,
    )
    return PublicationContext(
        root=repo,
        governance=governance,
        head=current_head,
        proof_head=proof_head,
        branch=str(branch),
        role_policy=policy,
        topology=remote_topology,
        remotes=configured_remotes,
        release_tags=release_tags,
        ref_admissions=ref_admissions,
        proof_admission=proof_admission,
        audit=audit,
        independent_verification=independent_verification,
        release_policy=release_policy,
        required_gaps=gaps,
        verdict=local_verdict,
    )


def blocked_publication_action(context: PublicationContext) -> str:
    """Name a blocked publish's first owned continuation: repair, peer policy, then proof."""
    reports = (
        context.audit,
        context.topology,
        context.release_policy,
        context.independent_verification,
        context.proof_admission,
    )
    return next((str(report["next_action"]) for report in reports if report.get("next_action")), "")


def publication_readiness_result(
    context: PublicationContext,
    *,
    expect_head: str | None,
    probe_remote: bool,
) -> EthosResult:
    """Return the complete no-push readiness result for any thin transport."""
    target_ref = publication_target_ref_for_source(context.role_policy, context.branch)
    ref_admissions = {
        peer_id: publication_ref_admission(
            context.topology,
            policy=context.role_policy,
            target_ref=target_ref,
            release_tags=context.release_tags,
            remote_name=remote,
        )
        for peer_id, remote in context.remotes.items()
    }
    remote_observations = _remote_observations(
        repo=context.root,
        branch=target_ref.removeprefix("refs/heads/") if target_ref else context.branch,
        remotes=context.remotes,
        probe_remote=probe_remote,
    )
    local_ci_fallback = fallback_projection(context.proof_admission)
    publication = publication_readiness(
        branch=str(context.branch),
        head=context.head,
        local_ok=context.verdict == "pass",
        policy=context.role_policy,
        local_ci_fallback=local_ci_fallback,
        topology=context.topology,
        remote_observations=remote_observations,
    )
    remote_push = str(publication.get("remote_push") or "not_performed")
    publish_summary = {
        "mode": "local_readiness",
        "local_readiness": context.verdict == "pass",
        "remote_push": remote_push,
        "remote_publication_state": str(publication.get("remote_state") or "deferred"),
        "remote_states": {
            key: str(_object(value.get("availability")).get("state") or "not_probed")
            for key, value in remote_observations.items()
        },
        "remote_sync_states": {
            key: str(_object(value.get("sync")).get("state") or "not_checked")
            for key, value in remote_observations.items()
        },
        "remote_mutation_allowed": bool(ref_admissions)
        and all(
            admission.get("remote_mutation_allowed") is True
            for admission in ref_admissions.values()
        ),
        "hosted_ci_status_claimed": False,
        "independent_verification": str(
            context.independent_verification.get("evidence_class") or "local_readiness"
        ),
        "next_publication_action": str(publication.get("next_action") or ""),
    }
    publish_next_action = (
        str(publication.get("next_action") or "")
        if context.verdict == "pass"
        else blocked_publication_action(context) or "ethos land --json"
    )
    # Read-only tracking synchronization observes an existing remote ref; it never
    # upgrades this no-push command into an executed publication transition.
    publication_verdict: Verdict = "block" if context.verdict == "block" else "unknown"
    publish_expected_state = _publish_expected_state(
        context,
        remote_observations=remote_observations,
        ref_admissions=ref_admissions,
    )
    publish_decision = admission_decision(
        subject=MutationSubject(
            action="remote.publish",
            resource=target_ref or "refs/<kind>/<name>",
            expected_state=publish_expected_state,
        ),
        verdict=publication_verdict,
        basis=DecisionBasis(
            enforcement_boundary="remote_ref_transition",
            identity_basis="not_evaluated",
            state_bindings=tuple(publish_expected_state),
            evidence_boundary="local_readiness_and_remote_availability",
            verifier_provenance="current_runner",
            time_basis="evaluation_time",
        ),
        policy_ref="commitment:publish-admission",
        required_gaps=context.required_gaps,
        why=(str(publication.get("remote_state") or "remote_publication_deferred"),),
        next_action=publish_next_action,
    )
    return EthosResult(
        command="publish",
        verdict=context.verdict,
        state=(
            "local_publish_ready"
            if context.verdict == "pass"
            else "blocked"
            if context.verdict == "block"
            else "unknown"
        ),
        summary=publish_summary,
        required_gaps=context.required_gaps,
        next_action=publish_next_action,
        governance_context=context.governance,
        data={
            "repository_audit": context.audit,
            "independent_verification": context.independent_verification,
            "remote_push": remote_push,
            "remote_topology": context.topology,
            "publication_ref_admissions": ref_admissions,
            "remote_observations": remote_observations,
            "local_ci_fallback": local_ci_fallback,
            "publication": publication,
            "mutation": mutation_envelope(
                command="publish",
                apply=False,
                authorized=False,
                expect_head=expect_head,
                decision=publish_decision,
            ),
        },
    )
