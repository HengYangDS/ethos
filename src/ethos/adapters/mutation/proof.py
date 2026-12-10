"""Generic proof Attestation issuance, persistence, and admission."""

from collections.abc import Mapping
from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING

import ethos.adapters.mutation.proof_admission
from ethos.adapters.actor import process_actor
from ethos.adapters.admission.current.authority import resolve_current_authority
from ethos.adapters.mutation.proof_artifacts import artifact_checks
from ethos.adapters.mutation.proof_artifacts import cited_when_large
from ethos.adapters.mutation.proof_artifacts import normalize_checks
from ethos.adapters.mutation.proof_artifacts import write_proof_artifact
from ethos.adapters.mutation.proof_validation import plan_from_statement
from ethos.adapters.mutation.proof_validation import proof_statement_gaps
from ethos.adapters.openspec.archive_readiness import archive_readiness_gaps
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.repo.dependency_acceptance import dependency_acceptance_gaps
from ethos.adapters.repo.gate_policy import resolve_gate_policy
from ethos.adapters.repo.git import current_branch
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.hook.observation import hook_runtime_binding
from ethos.adapters.repo.profile import repository_identity
from ethos.adapters.repo.runtime.selection import runtime_command
from ethos.adapters.repo.status.bindings import lease_generation
from ethos.adapters.repo.status.bindings import leases_by_branch
from ethos.adapters.repo.worktree_postimage import observe_execution_source
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.outcome import Outcome
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import gate_outcome
from ethos.contracts.outcome import outcome_of
from ethos.contracts.outcome import refusal
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.plan import compile_plan
from ethos.contracts.plan import proof_effect_digest
from ethos.contracts.proof.plan import PROOF_BY_VALUE
from ethos.contracts.proof.plan import PROOF_PREDICATES
from ethos.contracts.proof.plan import AcceptancePurpose
from ethos.contracts.proof.plan import execution_source_gaps
from ethos.contracts.proof.plan import proof_acceptance_purpose
from ethos.contracts.semantic import Attestation
from ethos.contracts.semantic import Commitment
from ethos.contracts.semantic import Facts
from ethos.contracts.semantic import canonical_json_digest
from ethos.contracts.value import mutable_json
from ethos.contracts.verdict import execution_succeeded
from ethos.contracts.verdict import report_verdict
from ethos.repository.policy.quality.obligations import quality_obligation_detail

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.adapters.admission.current.resolution import CurrentResolution


def _proof_issue_values(
    payload: Mapping[str, object],
) -> tuple[
    TransitionPlan,
    tuple[dict[str, object], ...],
    str,
    str,
    str,
    str,
    datetime | None,
    str,
    tuple[str, ...],
]:
    """Validate the entity-free proof issuance payload."""
    plan = payload.get("plan")
    checks = payload.get("checks")
    verdict = payload.get("verdict")
    issuer = payload.get("issuer")
    scope = payload.get("scope")
    boundary = payload.get("boundary")
    issued_at = payload.get("issued_at")
    objective = payload.get("objective", "ethos proof")
    required_gaps = payload.get("required_gaps", ())
    if not isinstance(plan, TransitionPlan):
        msg = "proof_attestation_plan_invalid"
        raise TypeError(msg)
    if not isinstance(checks, tuple):
        msg = "proof_attestation_checks_invalid"
        raise TypeError(msg)
    if (
        not isinstance(verdict, str)
        or not isinstance(issuer, str)
        or not isinstance(scope, str)
        or not isinstance(boundary, str)
        or not isinstance(objective, str)
        or not all((issuer, scope, boundary, objective))
    ):
        msg = "proof_attestation_payload_invalid"
        raise TypeError(msg)
    if verdict not in {"pass", "block", "unknown"}:
        msg = "proof_attestation_verdict_invalid"
        raise ValueError(msg)
    if issued_at is not None and not isinstance(issued_at, datetime):
        msg = "proof_attestation_issued_at_invalid"
        raise TypeError(msg)
    if not isinstance(required_gaps, tuple):
        msg = "proof_attestation_required_gaps_invalid"
        raise TypeError(msg)
    normalized_required_gaps: tuple[str, ...] = tuple(
        gap for gap in required_gaps if isinstance(gap, str)
    )
    if len(normalized_required_gaps) != len(required_gaps):
        msg = "proof_attestation_required_gaps_invalid"
        raise TypeError(msg)
    normalized_checks = normalize_checks(checks, allow_empty=verdict != "pass")
    return (
        plan,
        normalized_checks,
        verdict,
        issuer,
        scope,
        boundary,
        issued_at,
        objective,
        normalized_required_gaps,
    )


def assert_proof_execution_source(
    root: Path,
    plan: TransitionPlan,
    *,
    checks: tuple[dict[str, object], ...] = (),
) -> None:
    """Fence exact-commit execution and retain completed checks if source drifts."""
    head = str(plan.facts.get("head") or "")
    gaps = execution_source_gaps(plan.facts)
    cause: ValueError | None = None
    try:
        if not gaps and (
            current_tracked_head(root) != head
            or observe_execution_source(root, head, str(plan.facts.get("tree") or ""))
            != plan.facts["values"]["execution_source"]
        ):
            gaps = ("proof_execution_source_changed",)
    except ValueError as error:
        gaps, cause = outcome_of(error).gaps, error
    if not gaps:
        return
    if not checks:
        raise refusal(*gaps) from cause
    artifact = write_proof_artifact(local_state_root(root), head, checks)
    raise ProcessExecutionError(
        gaps[0],
        reason="execution_source_correspondence_failed",
        cwd=str(root),
        observation={
            "required_gaps": list(gaps),
            "artifact_reference": artifact,
            "proof_attestation_selected": False,
        },
    ) from cause


def _assert_proof_issuance_currentness(root: Path, plan: TransitionPlan) -> str:
    """Reject mutable repository or authority drift before proof issuance."""
    head = str(plan.facts.get("head") or "")
    if (
        current_tracked_head(root) != head
        or current_tree(root, head) != plan.facts.get("tree")
        or repository_identity(root, tree_ref=head) != plan.facts.get("repository")
    ):
        message = "proof_attestation_live_facts_stale"
        raise ValueError(message)
    values = plan.facts.get("values")
    fact_values = values if isinstance(values, Mapping) else {}
    expected_lease = fact_values.get("lease_generation")
    if not isinstance(expected_lease, Mapping):
        return head
    branch = str(expected_lease.get("lane_ref") or "")
    if not branch or current_branch(root) != branch:
        message = "proof_attestation_live_facts_stale"
        raise ValueError(message)
    lease = leases_by_branch(root).get(branch, {})
    if mutable_json(expected_lease) != mutable_json(lease_generation(lease)):
        message = "proof_lease_generation_stale"
        raise ValueError(message)
    authority = resolve_current_authority(
        root=root,
        branch=branch,
        lease=lease,
        actor=process_actor(),
        current_head=head,
    )
    if authority.verdict != "pass":
        raise ValueError(authority.reason)
    return head


def issue_proof_attestation(root: Path, payload: Mapping[str, object]) -> Attestation:
    """Issue a proof with a self-contained plan and executed-check closure."""
    plan, checks, verdict, issuer, scope, boundary, issued_at, objective, required_gaps = (
        _proof_issue_values(payload)
    )
    if plan.verdict != "pass":
        msg = "proof_plan_not_admitted"
        raise ValueError(msg)
    head = _assert_proof_issuance_currentness(root, plan)
    assert_proof_execution_source(root, plan, checks=checks)
    commitment = (
        Commitment.model_validate(mutable_json(plan.commitment), strict=False)
        if plan.commitment is not None
        else None
    )
    policy = resolve_gate_policy(
        root,
        tree_ref=head,
        gate_ids=tuple(node.id for node in plan.nodes),
        acceptance_purpose=proof_acceptance_purpose(plan.policy),
    )
    if (
        not head
        or (commitment.digest() if commitment is not None else None) != plan.inputs.commitment
        or policy.digest != plan.inputs.policy
        or plan.inputs.prior_attestations != canonical_json_digest(plan.prior_attestations)
        or plan.inputs.effect
        != proof_effect_digest(
            commitment=plan.inputs.commitment,
            facts=plan.inputs.facts,
            policy=plan.inputs.policy,
            nodes=plan.nodes,
        )
    ):
        msg = "proof_plan_binding_mismatch"
        raise ValueError(msg)
    execution_order = tuple(node.id for node in plan.nodes)
    checks_by_id = {str(check["action_id"]): check for check in checks}
    if set(checks_by_id) != set(execution_order):
        msg = "proof_attestation_check_plan_mismatch"
        raise ValueError(msg)
    normalized = tuple(checks_by_id[gate_id] for gate_id in execution_order)
    if gaps := dependency_acceptance_gaps(
        root,
        head,
        plan.policy,
        normalized,
        acceptance_purpose=proof_acceptance_purpose(plan.policy),
    ):
        raise refusal(*gaps)
    checks_pass = all(execution_succeeded(check) for check in normalized)
    source_tree = str(plan.facts.get("tree") or "")
    if quality_gaps := policy.result_gaps(normalized, source_tree=source_tree):
        artifact = write_proof_artifact(local_state_root(root), head, normalized)
        declared = report_verdict({"verdict": verdict})
        refused = Outcome.of(declared, *required_gaps, *quality_gaps).combine(
            gate_outcome(normalized)
        )
        detail = quality_obligation_detail(plan.policy, normalized, source_tree=source_tree)
        raise OutcomeError(
            refused,
            message=quality_gaps[0],
            observation={
                "required_gaps": list(refused.gaps),
                "artifact_reference": artifact,
                "proof_attestation_selected": False,
                **({"quality_obligation_detail": detail} if detail else {}),
            },
        )
    if verdict == "pass" and (required_gaps or not checks_pass):
        msg = "proof_attestation_verdict_mismatch"
        raise ValueError(msg)
    artifact = write_proof_artifact(local_state_root(root), head, normalized)
    issued = issued_at or datetime.now(UTC)
    carried = Attestation.issue(
        {
            "schema_version": 2,
            "predicate": PROOF_BY_VALUE,
            "verifier": issuer,
            "subject": f"git:commit:{head}",
            "issued_at": issued,
            "valid_from": issued,
            "valid_until": None,
            "verdict": verdict,
            "payload": {
                "kind": PROOF_BY_VALUE,
                "body": {
                    "claim": {"objective": objective, "verdict": verdict},
                    "scope": [scope],
                    "plane": "local",
                    "context": {"boundary": boundary},
                    "boundary": boundary,
                    "required_gaps": list(required_gaps),
                    "artifact": artifact,
                    "plan": plan.model_dump(mode="json"),
                },
            },
            "relations": (),
            "advisories": (),
            "evidence_refs": (str(artifact["sha256"]),),
            "commitment_digest": plan.inputs.commitment,
            "facts_digest": plan.inputs.facts,
            "plan_digest": plan.digest,
            "policy_digest": plan.inputs.policy,
            "effect_digest": plan.inputs.effect,
            "mints_authority": False,
        }
    )
    attestation = cited_when_large(local_state_root(root), carried, plan)
    gaps = proof_statement_gaps(attestation, normalized, root)
    structural_gaps = tuple(
        gap
        for gap in gaps
        if gap
        not in {
            "proof_attestation_verdict_block",
            "proof_attestation_verdict_unknown",
            "proof_attestation_check_not_passed",
            "trust_bearing_proof_missing",
        }
    )
    if structural_gaps:
        raise refusal(*structural_gaps)
    return attestation


def persist_proof_attestation(root: Path, attestation: Attestation) -> dict[str, object]:
    """Validate and select one proof Attestation in the sole Git set."""
    if attestation.predicate not in PROOF_PREDICATES or attestation.subject[:11] != "git:commit:":
        msg = "proof_attestation_binding_missing"
        raise ValueError(msg)
    checks, artifact_gaps = artifact_checks(local_state_root(root), attestation)
    gaps = artifact_gaps if checks is None else proof_statement_gaps(attestation, checks, root)
    structural_gaps = [
        gap
        for gap in gaps
        if gap
        not in {
            "proof_attestation_verdict_block",
            "proof_attestation_verdict_unknown",
            "proof_attestation_check_not_passed",
            "trust_bearing_proof_missing",
        }
    ]
    if structural_gaps:
        raise refusal(*structural_gaps)
    plan = plan_from_statement(attestation, root)
    assert_proof_execution_source(root, plan, checks=checks or ())
    return record_attestations(root, (attestation,))


def proof_plan(
    root: Path,
    *,
    resolution: CurrentResolution,
    gate_ids: tuple[str, ...] = (),
    full: bool = False,
    acceptance_purpose: AcceptancePurpose = "repository",
) -> TransitionPlan:
    """Compile one plan solely from a passing frozen current resolution."""
    if resolution.verdict != "pass":
        raise refusal(*resolution.required_gaps, verdict=resolution.verdict)
    authority = resolution.authority
    if authority is None or not authority.current_head or not authority.current_tree:
        message = "current_authority_unavailable"
        raise ValueError(message)
    head = authority.current_head
    work_lane = authority.required
    repository = repository_identity(root, tree_ref=head)
    policy = resolve_gate_policy(
        root, tree_ref=head, gate_ids=gate_ids, full=full, acceptance_purpose=acceptance_purpose
    )
    observed_scope = resolution.scope
    effective_paths = observed_scope.paths
    facts = Facts(
        repository=repository,
        head=head,
        tree=authority.current_tree,
        observed_at=datetime.now().astimezone(),
        values={
            "changed_paths": effective_paths,
            "change_id": resolution.change_id,
            "gate_ids": tuple(node.id for node in policy.nodes),
            **(
                {"acceptance_purpose": acceptance_purpose}
                if acceptance_purpose != "repository"
                else {}
            ),
            "execution_source": observe_execution_source(root, head, authority.current_tree),
            **(
                {
                    "selected_carrier": observed_scope.selected_carrier,
                    "path_attributions": observed_scope.attribution_projection(),
                }
                if observed_scope.paths or observed_scope.attributions
                else {}
            ),
            **({"lease_generation": lease_generation(resolution.lease)} if work_lane else {}),
        },
        source_refs=(
            "git:HEAD",
            "git:HEAD^{tree}",
            *(("lease:current-generation",) if work_lane else ()),
        ),
    )
    archive_authority = observed_scope.archive_authority if effective_paths else {}
    prior_attestations = {"openspec_archive": archive_authority} if archive_authority else {}
    archive_gaps = archive_readiness_gaps(
        root, change=resolution.change_id, tree=authority.current_tree
    )
    return compile_plan(
        resolution.commitment,
        facts,
        policy.nodes,
        policy=policy.projection,
        prior_attestations=prior_attestations,
        required_gaps=tuple(dict.fromkeys((*policy.gaps, *observed_scope.gaps, *archive_gaps))),
    )


def proof_attestation(root: Path, head: str) -> Attestation | None:
    """Return one resolved generic proof Attestation for one exact HEAD."""
    attestation, gaps = ethos.adapters.mutation.proof_admission.proof_attestation(
        root, head, store=local_state_root(root)
    )
    return attestation if not gaps else None


def proof_for_repository_transition(
    root: Path,
    head: str,
    *,
    attestation_id: str = "",
    recorded: Mapping[str, object] | None = None,
) -> tuple[Attestation | None, list[str]]:
    """Resolve the proof authority applicable to one repository transition."""
    return ethos.adapters.mutation.proof_admission.proof_attestation(
        root,
        head,
        repository_transition=True,
        store=local_state_root(root),
        attestation_id=attestation_id,
        recorded=recorded,
    )


def proof_gaps(
    root: Path,
    head: str,
    *,
    change_id: str | None = None,
    acceptance_purpose: AcceptancePurpose = "repository",
) -> list[str]:
    """Return fail-closed proof Attestation gaps for one exact HEAD."""
    try:
        store = local_state_root(root)
    except ValueError as error:
        if str(error) == "git_common_directory_unavailable":
            return ["attestation_set_repository_invalid"]
        raise
    _attestation, gaps = ethos.adapters.mutation.proof_admission.proof_attestation(
        root, head, store=store, change_id=change_id, acceptance_purpose=acceptance_purpose
    )
    return gaps


def proof_admission_report(
    root: Path,
    head: str,
    *,
    repository_transition: bool = False,
    attestation_id: str = "",
    recorded: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Project the one exact proof authority consumed by guarded transitions."""
    attestation, gaps = (
        proof_for_repository_transition(
            root, head, attestation_id=attestation_id, recorded=recorded
        )
        if repository_transition
        else ethos.adapters.mutation.proof_admission.proof_attestation(
            root,
            head,
            store=local_state_root(root),
            attestation_id=attestation_id,
        )
    )
    next_action = ""
    if gaps:
        try:
            next_action = runtime_command(
                root,
                "prove",
                "--root",
                root.resolve().as_posix(),
                "--full",
                "--execute",
                "--expect-head",
                head,
                "--json",
            )
        except ValueError as error:
            runtime_gap = str(error) or error.__class__.__name__
            if runtime_gap not in gaps:
                gaps.append(runtime_gap)
            next_action = hook_runtime_binding(root)["next_action"]
    if attestation is None:
        return {
            "verdict": "block",
            "state": "missing",
            "selection": "repository_transition" if repository_transition else "current_commitment",
            "attestation": {},
            "required_gaps": gaps or ["proof_not_proven"],
            "next_action": next_action,
        }
    plan = plan_from_statement(attestation, root)
    return {
        "verdict": "pass",
        "state": "admitted",
        "selection": "repository_transition" if repository_transition else "current_commitment",
        "attestation": {
            "id": attestation.id,
            "predicate": attestation.predicate,
            "verdict": attestation.verdict,
            # A re-created tag's recorded proof attests its original commit, not `head`.
            "commit": attestation.subject.removeprefix("git:commit:"),
            "tree": str(plan.facts.get("tree") or ""),
            "commitment": plan.commitment,
            "commitment_digest": attestation.commitment_digest,
            "facts_digest": attestation.facts_digest,
            "plan_digest": attestation.plan_digest,
            "policy_digest": attestation.policy_digest,
            "effect_digest": attestation.effect_digest,
            "gate_ids": tuple(node.id for node in plan.nodes),
        },
        "required_gaps": [],
        "next_action": "",
    }
