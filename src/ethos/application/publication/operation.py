"""Shared application operations for exact peer publication and continuation."""

import shlex
from collections.abc import Callable
from collections.abc import Mapping
from functools import wraps
from pathlib import Path
from typing import TYPE_CHECKING

from ethos.adapters.mutation.decision import admission_decision
from ethos.adapters.mutation.decision import mutation_envelope
from ethos.adapters.mutation.publication.absorption import absorbed_proposals
from ethos.adapters.mutation.publication.execution import apply_remote_publication_effect
from ethos.adapters.mutation.publication.request import compile_remote_publication_request
from ethos.adapters.mutation.publication.request import observe_publication_request
from ethos.adapters.mutation.publication.request import observe_remote_publication_effect
from ethos.adapters.mutation.publication.request import persist_remote_publication_request
from ethos.adapters.mutation.publication.retirement import proposal_retirement_followup
from ethos.adapters.repo.git import current_head
from ethos.application.publication.hosted import OPEN_HOSTED_GAPS
from ethos.application.publication.hosted import hosted_observation
from ethos.application.publication.hosted import refuse_unproven_rehearsal
from ethos.application.publication.inspection import blocked_publication_action
from ethos.application.publication.inspection import observe_publication
from ethos.application.publication.inspection import publication_readiness_result
from ethos.contracts.admission import DecisionBasis
from ethos.contracts.admission import MutationSubject
from ethos.contracts.codes.gaps import gap_code
from ethos.contracts.codes.gaps import repair_for
from ethos.contracts.operations.publish import PublishRequest
from ethos.contracts.publication import PublicationEffect
from ethos.contracts.verdict import Verdict
from ethos.contracts.verdict import reduce_verdicts
from ethos.contracts.verdict import report_verdict
from ethos.normalization.coercion import string_mapping
from ethos.normalization.coercion import string_sequence
from ethos.repository.release.publication import RELEASE_REF_ROLES
from ethos.repository.release.publication import ROLE_RELEASE_PUBLICATION
from ethos.repository.release.publication import select_publication_peers
from ethos.result import EthosResult

if TYPE_CHECKING:
    from ethos.application.publication.inspection import PublicationContext
    from ethos.contracts.plan import TransitionPlan
from ethos.application.catalog import invoke
from ethos.application.invocation import profile_failure_result
from ethos.application.publication.request_gaps import publication_admission_gaps
from ethos.application.publication.request_gaps import publication_request_gaps
from ethos.contracts.semantic import model_digest
from ethos.repository.profile import load_repository_profile

# One publish operation's body, which `publishing` runs on the resolved root.
type PublishImplementation = Callable[[Path, PublishRequest], EthosResult]


def _publication_effect_observation(
    *,
    repo: Path,
    target_refs: tuple[str, ...],
    current_head: str,
    remotes: dict[str, str],
    proof_admission: Mapping[str, object],
    ref_admissions: dict[str, dict[str, object]],
    probe_remote: bool,
    retire: bool,
) -> tuple[
    PublicationEffect | None,
    dict[str, dict[str, object]],
    dict[str, dict[str, object]],
    tuple[str, ...],
    Verdict,
]:
    """Compile one effect and its admission reports from live peer facts."""
    if not (probe_remote and target_refs and remotes):
        return (None, {}, {}, (), "pass")
    source_ref = target_refs[0] if target_refs[0].startswith("refs/tags/") else current_head
    effect, observations, effect_gaps = observe_remote_publication_effect(
        root=repo,
        source_ref=source_ref,
        target_refs=target_refs,
        remotes=remotes,
        ref_admissions=ref_admissions,
        retire=retire,
    )
    admission_gaps, reports = publication_admission_gaps(
        repo=repo,
        target_refs=target_refs,
        source_object_oid=effect.source.object_oid if effect is not None else current_head,
        remotes=remotes,
        observations=observations,
        effect_gaps=effect_gaps,
        proof_admission=proof_admission,
        retire=retire,
    )
    effect_verdict: Verdict = (
        "block"
        if any(
            not gap.startswith("publication_remote_observation_unavailable:") for gap in effect_gaps
        )
        else "unknown"
        if effect_gaps
        else "pass"
    )
    verdict = reduce_verdicts(effect_verdict, *(report_verdict(item) for item in reports.values()))
    return (effect, observations, reports, admission_gaps, verdict)


def publishing(implementation: PublishImplementation) -> PublishImplementation:
    """Run a publish implementation on the resolved root, past the profile guard."""

    @wraps(implementation)
    def publishing(root: Path, request: PublishRequest) -> EthosResult:
        repo = root.resolve()
        if load_repository_profile(repo).state == "invalid":
            return profile_failure_result("publish", repo)
        return implementation(repo, request)

    return publishing


@publishing
def report_readiness(root: Path, request: PublishRequest) -> EthosResult:
    """Run `publish.readiness`; only `invoke` calls it."""
    context = observe_publication(
        root, apply=False, authorized=False, expect_head=request.expect_head, target_refs=()
    )
    return publication_readiness_result(
        context, expect_head=request.expect_head, probe_remote=request.probe_remote
    )


@publishing
def observe_hosted(root: Path, request: PublishRequest) -> EthosResult:
    """Run `publish.hosted.observe`; only `invoke` calls it.

    The verdict is the observation's own: a peer that failed or holds no run blocks, one that is
    still running or not readable is unknown, and only a run that may still conclude asks again.
    A repository that declares no CI peer has none to fail: it passes as `no_ci_peer`, and the
    summary counts the peers that were observed.
    """
    head = current_head(root)
    if request.expect_head not in {None, head}:
        return EthosResult(
            command="publish",
            verdict="block",
            state="blocked",
            required_gaps=("expect_head_mismatch",),
        )
    observation = hosted_observation(root, head, rehearsal=True)
    gaps = tuple(string_sequence(observation["observation_gaps"]))
    undecided = all(gap_code(gap) in OPEN_HOSTED_GAPS for gap in gaps)
    again = ("ethos", "publish", "--observe-hosted", "--expect-head", head)
    # A declaration that could not be observed carries its step in the observation;
    # otherwise the first gap is the one that decided, and its repair is the step.
    declared = str(observation.get("next_action") or "")
    peers = string_mapping(observation["peers"])
    return EthosResult(
        command="publish",
        verdict=("unknown" if undecided else "block") if gaps else "pass",
        state=str(observation["state"]),
        summary={"mode": "hosted_observation", "source_head": head, "ci_peers": len(peers)},
        required_gaps=gaps,
        next_action=shlex.join((*again, "--root", root.as_posix(), "--json"))
        if observation["state"] == "running"
        else (declared or repair_for(gaps[0]))
        if gaps
        else "",
        data={"hosted_observation": observation},
    )


@publishing
def project_publication(root: Path, request: PublishRequest) -> EthosResult:
    """Run the probe, apply and retirement operations through the sole execution path.

    Only `invoke` calls it. One full-ref plan is derived, or a receipt's plan replayed.
    """
    gaps: list[str] = []
    observations: dict[str, dict[str, object]] = {}
    push_admission: dict[str, dict[str, object]] = {}
    receipt_request: dict[str, object] = {}
    plan: TransitionPlan | None = None
    effect: PublicationEffect | None = None
    target_refs = request.target_refs
    replay = request.receipt is not None
    if replay:
        receipt_request = {"path": request.receipt or "", "sha256": request.receipt_sha256 or ""}
        plan, effect, target_refs, gaps = observe_publication_request(
            root, str(receipt_request["path"]), str(receipt_request["sha256"])
        )
    retirement = effect.retirement if effect is not None else request.retire
    if effect is not None and effect.retirement != request.retire:
        # The argv shows a deletion: a retirement applies only with --retire, nothing else with it.
        gaps.append("remote_publication_receipt_retire_mismatch")
    projection_verdict: Verdict = "block" if gaps else "pass"
    selected_ids = (
        tuple(target.id for target in effect.targets) if effect is not None else request.peer_ids
    )
    context = observe_publication(
        root,
        apply=False,
        authorized=request.authorize,
        expect_head=request.expect_head,
        target_refs=target_refs,
        peer_ids=selected_ids,
        retire=retirement,
    )
    current_head = context.head
    gaps.extend(context.required_gaps)
    selected_remotes, selection_gaps = select_publication_peers(context.remotes, selected_ids)
    request_gaps = publication_request_gaps(
        repo=root,
        apply=request.apply,
        authorize=request.authorize,
        expect_head=request.expect_head,
        receipt=request.receipt,
        probe_remote=request.probe_remote,
        current_head=current_head,
        target_refs=target_refs,
        remotes=context.remotes,
    )
    request_gaps.extend(selection_gaps)
    gaps.extend(request_gaps)
    if not replay and (not request_gaps):
        effect, observations, push_admission, admission_gaps, projection_verdict = (
            _publication_effect_observation(
                repo=root,
                probe_remote=request.probe_remote,
                retire=request.retire,
                target_refs=target_refs,
                current_head=current_head,
                remotes=selected_remotes,
                proof_admission=context.proof_admission,
                ref_admissions=context.ref_admissions,
            )
        )
        gaps.extend(admission_gaps)
        if effect is not None:
            proof = string_mapping(context.proof_admission.get("attestation"))
            if proof:
                proof = {**proof, "selection": str(context.proof_admission.get("selection") or "")}
            plan = compile_remote_publication_request(root=root, effect=effect, proof=proof)
            gaps.extend(plan.required_gaps)
            projection_verdict = reduce_verdicts(projection_verdict, plan.verdict)
    if effect is not None and effect.source.peeled_commit != context.proof_head:
        gaps.append("remote_publication_receipt_head_mismatch")
        projection_verdict = "block"
    gaps = list(dict.fromkeys(gaps))
    verdict = reduce_verdicts(
        context.verdict,
        projection_verdict,
        "block" if request_gaps else "pass",
        required_gaps=tuple(gaps),
    )
    if not replay and plan is not None and verdict == "pass":
        receipt_request = persist_remote_publication_request(root, plan)
    execution: dict[str, object] = {"state": "not_applied", "required_gaps": []}
    # Only a replayed receipt applies; a derived request is persisted for its own replay.
    if request.apply and verdict == "pass" and (plan is not None):
        execution = apply_remote_publication_effect(root=root, plan=plan)
        gaps = list(dict.fromkeys((*gaps, *string_sequence(execution.get("required_gaps")))))
        verdict = reduce_verdicts(verdict, report_verdict(execution))
    result = _publication_result(
        root,
        context,
        target_refs=target_refs,
        peer_ids=request.peer_ids,
        retirement=retirement,
        replay=replay,
        apply=request.apply,
        authorize=request.authorize,
        expect_head=request.expect_head,
        request=receipt_request,
        plan=plan,
        effect=effect,
        observations=observations,
        push_admission=push_admission,
        execution=execution,
        verdict=verdict,
        gaps=gaps,
    )
    return _release_observation(root, context, request, result, refused=bool(request_gaps))


def _release_observation(
    root: Path,
    context: PublicationContext,
    request: PublishRequest,
    result: EthosResult,
    *,
    refused: bool,
) -> EthosResult:
    """State a release ref's hosted runs at its admitted probe, and refuse nothing for them.

    Only a rebuild's own step reaches here naming a record: every user-facing operation refuses
    that field beside refs, a receipt or a retirement, so no argv can turn the skip below on.
    """
    roles = {str(admission["role"]) for admission in context.ref_admissions.values()}
    skipped = not request.probe_remote or request.retire or request.rebuild or refused
    if skipped or not RELEASE_REF_ROLES & roles:
        return result
    rehearsal = ROLE_RELEASE_PUBLICATION in roles
    observed = hosted_observation(root, context.proof_head, rehearsal=rehearsal)
    result = result.replace(data={**result.data, "hosted_observation": observed})
    return refuse_unproven_rehearsal(result, observed) if rehearsal else result


def _publication_result(
    repo: Path,
    context: PublicationContext,
    *,
    target_refs: tuple[str, ...],
    peer_ids: tuple[str, ...],
    retirement: bool,
    replay: bool,
    apply: bool,
    authorize: bool,
    expect_head: str | None,
    request: dict[str, object],
    plan: TransitionPlan | None,
    effect: PublicationEffect | None,
    observations: dict[str, dict[str, object]],
    push_admission: dict[str, dict[str, object]],
    execution: dict[str, object],
    verdict: Verdict,
    gaps: list[str],
) -> EthosResult:
    """Project confirmed peer effects and the independently admitted local continuation."""
    current_head = context.head
    selected_ids = (
        tuple(target.id for target in effect.targets)
        if effect is not None
        else tuple(peer_id for peer_id in context.remotes if not peer_ids or peer_id in peer_ids)
    )
    unselected_ids = tuple(peer_id for peer_id in context.remotes if peer_id not in selected_ids)
    target_refs = (
        tuple(update.target_ref for update in effect.targets[0].updates)
        if effect is not None
        else target_refs
    )
    state = (
        ("retired" if retirement else "published")
        if apply and verdict == "pass"
        else str(execution.get("state") or "not_applied")
        if apply and execution.get("state") != "not_applied"
        else ("ready_to_retire" if retirement else "ready_to_publish")
        if verdict == "pass"
        else "observation_unknown"
        if verdict == "unknown"
        else "blocked"
    )
    retirement_next_action = (
        next(
            (
                str(report["next_action"])
                for report in push_admission.values()
                if report_verdict(report) != "pass" and report.get("next_action")
            ),
            "",
        )
        if retirement
        else ""
    )
    next_action = (
        shlex.join(
            (
                "ethos",
                "publish",
                *(("--retire",) if retirement else ()),
                "--receipt",
                str(request["path"]),
                "--receipt-sha256",
                str(request["sha256"]),
                "--apply",
                "--authorize",
                "--expect-head",
                current_head,
                "--root",
                str(repo),
                "--json",
            )
        )
        if not apply and verdict == "pass"
        else ""
        if apply and verdict == "pass"
        else retirement_next_action
        or blocked_publication_action(context)
        or shlex.join(
            (
                "ethos",
                "publish",
                *(("--retire",) if retirement else ()),
                *(item for target_ref in target_refs for item in ("--ref", target_ref)),
                *(
                    item
                    for peer_id in (peer_ids or (selected_ids if unselected_ids else ()))
                    for item in ("--peer", peer_id)
                ),
                "--probe-remote",
                "--expect-head",
                current_head,
                "--root",
                repo.resolve().as_posix(),
                "--json",
            )
        )
    )
    absorbed: dict[str, list[str]] = {}
    unobserved: list[str] = []
    if apply and verdict == "pass" and not retirement and effect is not None:
        absorbed, unobserved = absorbed_proposals(repo, effect)
        if absorbed:
            next_action = shlex.join(
                (
                    "ethos",
                    "publish",
                    "--retire",
                    *(
                        item
                        for ref in sorted({ref for refs in absorbed.values() for ref in refs})
                        for item in ("--ref", ref)
                    ),
                    *(item for peer_id in absorbed for item in ("--peer", peer_id)),
                    "--probe-remote",
                    "--expect-head",
                    current_head,
                    "--root",
                    repo.resolve().as_posix(),
                    "--json",
                )
            )
    followup: dict[str, object] = {}
    if retirement and apply and (verdict == "pass") and (effect is not None):
        references = tuple(
            dict.fromkeys(
                update.target_ref for target in effect.targets for update in target.updates
            )
        )
        followup = proposal_retirement_followup(repo, references)
        if followup["state"] != "complete":
            state = "retirement_pending"
            next_action = str(followup["next_action"])
            gaps = list(dict.fromkeys((*gaps, *string_sequence(followup["required_gaps"]))))
            verdict = reduce_verdicts(verdict, report_verdict(followup), required_gaps=tuple(gaps))
    decision = admission_decision(
        subject=MutationSubject(
            action="remote.publish",
            resource=",".join(target_refs) or "refs/<kind>/<name>",
            expected_state={
                "root": repo.resolve().as_posix(),
                "source_head": current_head,
                "target_refs": target_refs,
                "effect_digest": model_digest(effect) if effect is not None else "",
                "plan_digest": plan.digest if plan is not None else "",
            },
        ),
        verdict=verdict,
        basis=DecisionBasis(
            enforcement_boundary="remote_ref_transition",
            identity_basis="immutable_request_receipt" if replay else "configured_push_identity",
            state_bindings=("root", "source_head", "target_refs", "plan_digest", "effect_digest"),
            evidence_boundary="exact_head_proof_and_live_remote_ref_observation",
            verifier_provenance="current_runner",
            time_basis="evaluation_time",
        ),
        policy_ref="commitment:publish-admission",
        required_gaps=tuple(gaps),
        next_action=next_action,
    )
    remote_effect = effect.model_dump(mode="json") if effect is not None else {}
    remote_effect.update(execution)
    return EthosResult(
        command="publish",
        verdict=verdict,
        state=state,
        summary={
            "mode": "publication_receipt_apply" if replay else "publication",
            "target_refs": target_refs,
            "source_head": current_head,
            "remote_push": _remote_push(execution)
            if execution.get("state") == "applied"
            else state
            if state in {"partial", "outcome_unknown"}
            else "not_performed",
            "declared_peer_count": len(context.remotes),
            "selected_peer_ids": list(selected_ids),
            "unselected_peer_ids": list(unselected_ids),
            "cross_provider_atomicity_claimed": False,
        },
        required_gaps=tuple(gaps),
        next_action=next_action,
        user_decision_required=bool(followup.get("user_decision_required")),
        governance_context=context.governance,
        data={
            "repository_audit": context.audit,
            "independent_verification": context.independent_verification,
            "proof_admission": dict(context.proof_admission),
            "remote_topology": context.topology,
            "release_policy": context.release_policy,
            "remote_observations": observations,
            "push_admission": push_admission,
            "remote_effect": remote_effect,
            "retirement_followup": followup,
            "absorbed_proposals": absorbed,
            "absorbed_proposals_unobserved": unobserved,
            "transition_plan": plan.model_dump(mode="json") if plan is not None else {},
            "request_receipt": request,
            "mutation": mutation_envelope(
                command="publish",
                apply=apply,
                authorized=authorize,
                expect_head=expect_head,
                decision=decision,
            ),
        },
    )


def publish_repository(
    root: Path,
    *,
    apply: bool = False,
    authorize: bool = False,
    expect_head: str | None = None,
    probe_remote: bool = False,
    target_refs: tuple[str, ...] = (),
    peer_ids: tuple[str, ...] = (),
    receipt: str | None = None,
    receipt_sha256: str | None = None,
    retire: bool = False,
    observe_hosted: bool = False,
    rebuild: str | None = None,
) -> EthosResult:
    """Observe or apply exact peer publication without owning local-ref retirement effects."""
    return invoke("publish", root, locals())


def _remote_push(execution: Mapping[str, object]) -> str:
    """Report a completed request that changed no peer as already applied, not as a push."""
    attempts = execution.get("attempts")
    unchanged = (
        isinstance(attempts, (list, tuple))
        and bool(attempts)
        and all(
            isinstance(attempt, Mapping) and attempt.get("state") == "already_applied"
            for attempt in attempts
        )
    )
    return "already_applied" if unchanged else "applied"
