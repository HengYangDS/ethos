"""Transport-independent candidate, accepted and release integration operations."""

from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import cast

import ethos.adapters.repo.git as git
from ethos.adapters.admission.control.replacement import control_replacement_report
from ethos.adapters.admission.current.authority import identity_recovery
from ethos.adapters.holder_identity import identity_basis
from ethos.adapters.mutation.accepted.admission import candidate_to_accepted
from ethos.adapters.mutation.accepted.promotion import current_acceptance
from ethos.adapters.mutation.accepted.release import promote_release
from ethos.adapters.mutation.accepted.retag import mapped_retag
from ethos.adapters.mutation.branch_roles import pending_role_rebindings
from ethos.adapters.mutation.branch_roles import rebinding_report
from ethos.adapters.mutation.branch_roles import rename_legacy_roles
from ethos.adapters.mutation.decision import admission_decision
from ethos.adapters.mutation.decision import evaluate_closeout_mutation
from ethos.adapters.mutation.decision import evaluate_mutation
from ethos.adapters.mutation.decision import mutation_envelope
from ethos.adapters.mutation.landing import apply_land_to_candidate
from ethos.adapters.mutation.landing import candidate_transition_readiness
from ethos.adapters.openspec.profile import active_change_progress_report
from ethos.adapters.openspec.selection import selected_change
from ethos.adapters.repo.profile import profile_blocks_operation
from ethos.adapters.repo.status.workspace import integration_coordinates
from ethos.adapters.repo.status.workspace import workspace_status
from ethos.application.catalog import invoke
from ethos.application.invocation import profile_failure_result
from ethos.application.land.closeout import closeout_audit_root
from ethos.application.land.closeout import closeout_result
from ethos.application.land.closeout import land_next_action
from ethos.application.land.closeout import repository_audit_after_admission
from ethos.application.publication.hosted import hosted_observation
from ethos.contracts.admission import DecisionBasis
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.operations.land import LandRequest
from ethos.contracts.proof.plan import AcceptancePurpose
from ethos.contracts.semantic import Attestation
from ethos.contracts.verdict import Verdict
from ethos.contracts.verdict import reduce_verdicts
from ethos.contracts.verdict import report_verdict
from ethos.normalization.coercion import string_mapping
from ethos.normalization.coercion import string_sequence
from ethos.repository.context import repository_context
from ethos.result import EthosResult

# One land operation's body, which `_landing` runs inside its request's Change.
type LandImplementation = Callable[[Path, LandRequest], EthosResult]


def _observed_candidate_head(repo: Path, current_head: str) -> str:
    """Reobserve the candidate object without collecting unrelated workspace state."""
    return git.ref_head(repo, load_branch_role_policy(repo).candidate_branch) or current_head


def _stable_control_replacement(
    *,
    repo: Path,
    audit_root: Path,
    accepted_head: str,
    candidate_head: str,
    independent_verification_receipt: Path | None,
) -> tuple[dict[str, object], tuple[str, ...]]:
    if _observed_candidate_head(repo, accepted_head) != candidate_head:
        gaps = ("candidate_head_changed_after_closeout_audit",)
        return {"verdict": "unknown", "required_gaps": list(gaps)}, gaps
    report = control_replacement_report(
        candidate_root=audit_root,
        accepted_head=accepted_head,
        candidate_head=candidate_head,
        independent_verification_receipt=independent_verification_receipt,
    )
    return report, tuple(string_sequence(report.get("required_gaps")))


def _legacy_role_result(
    repo: Path, *, apply: bool, authorize: bool, expect_head: str | None
) -> EthosResult | None:
    """Report or finish a legacy role migration before any closeout reads the role refs.

    A worktree left on a renamed ref is bound first, and only by an authorized apply; otherwise
    the rename itself runs, or None when no legacy role ref remains.
    """
    current_head = git.current_head(repo)
    pending = pending_role_rebindings(repo)
    report = (
        rebinding_report(
            repo,
            pending,
            current_head=current_head,
            apply=apply,
            authorized=authorize,
            expect_head=expect_head,
        )
        if pending
        else rename_legacy_roles(
            repo,
            current_head=current_head,
            apply=apply,
            authorized=authorize,
            expect_head=expect_head,
        )
    )
    if report is None:
        return None
    return EthosResult(
        command="land",
        verdict=cast("Verdict", report["verdict"]),
        state=str(report["state"]),
        required_gaps=tuple(string_sequence(report["required_gaps"])),
        next_action=str(report["next_action"]),
        data={"branch_role_rebinding" if pending else "branch_role_rename": report},
    )


def _closeout_land_result(
    *,
    repo: Path,
    command: str,
    apply: bool,
    authorize: bool,
    expect_head: str | None,
    candidate_head: str | None,
    current_head: str,
    independent_verification_receipt: Path | None,
    identity_transition: bool = False,
) -> EthosResult:
    """Evaluate candidate-to-accepted closeout as one semantic transition."""
    audited_candidate_head = _observed_candidate_head(repo, current_head)
    update: dict[str, object] = {}
    if current_head == audited_candidate_head:
        policy = load_branch_role_policy(repo)
        update = (
            current_acceptance(
                root=repo,
                policy=policy,
                current_head=current_head,
                candidate_head=audited_candidate_head,
                expected_head=expect_head,
                status=integration_coordinates(repo, policy=policy),
            )
            or {}
        )
    completed = update.get("state") == "accepted_current"
    completed_effect = (
        Attestation.model_validate(update["attestation"])
        if update.get("state") == "accepted_materialization_pending"
        else None
    )
    decision = evaluate_closeout_mutation(
        apply=apply,
        authorized=authorize,
        expect_head=current_head if completed else expect_head,
        root=repo,
        current_head=current_head,
        completed_effect=completed_effect,
    )
    audit_root = closeout_audit_root(repo, decision)
    if candidate_head is not None and candidate_head != audited_candidate_head:
        decision = admission_decision(
            subject=decision.subject,
            verdict="block",
            basis=decision.basis,
            policy_ref=decision.policy_refs[0],
            required_gaps=("candidate_head_expectation_mismatch",),
            next_action="",
        )
    audit = repository_audit_after_admission(audit_root, decision)
    lifecycle = active_change_progress_report(audit_root)
    control_replacement, control_gaps = _stable_control_replacement(
        repo=repo,
        audit_root=audit_root,
        accepted_head=current_head,
        candidate_head=audited_candidate_head,
        independent_verification_receipt=independent_verification_receipt,
    )
    if (
        apply
        and candidate_head is None
        and string_mapping(control_replacement.get("subject")).get("verification_floor")
    ):
        control_gaps += ("control_replacement_candidate_head_required",)
    gaps = (
        tuple(string_sequence(audit.get("required_gaps")))
        + tuple(string_sequence(update.get("required_gaps")))
        + decision.required_gaps
        + tuple(string_sequence(lifecycle.get("required_gaps")))
        + control_gaps
    )
    verdict = reduce_verdicts(
        decision.verdict,
        report_verdict(audit),
        report_verdict(lifecycle),
        report_verdict(control_replacement),
        required_gaps=gaps,
    )
    if verdict == "pass" and apply:
        control_replacement, fresh_control_gaps = _stable_control_replacement(
            repo=repo,
            audit_root=audit_root,
            accepted_head=current_head,
            candidate_head=audited_candidate_head,
            independent_verification_receipt=independent_verification_receipt,
        )
        gaps = tuple(dict.fromkeys((*gaps, *fresh_control_gaps)))
        verdict = reduce_verdicts(
            verdict,
            report_verdict(control_replacement),
            required_gaps=gaps,
        )
    if verdict == "pass" and not completed:
        update = candidate_to_accepted(
            root=repo,
            authorized=authorize,
            expect_head=expect_head,
            candidate_head=audited_candidate_head,
            control_replacement_receipt=string_mapping(
                string_mapping(control_replacement.get("independent_verification")).get("receipt")
            ),
            apply=apply,
            identity_transition=identity_transition,
            completed_effect=completed_effect,
        )
        gaps = tuple(dict.fromkeys((*gaps, *string_sequence(update.get("required_gaps")))))
        verdict = reduce_verdicts(verdict, report_verdict(update), required_gaps=gaps)
    return closeout_result(
        repo=repo,
        command=command,
        apply=apply,
        authorize=authorize,
        expect_head=expect_head,
        accepted_head=current_head,
        candidate_head=audited_candidate_head,
        audit_root=audit_root,
        audit=audit,
        lifecycle=lifecycle,
        update=update,
        gaps=gaps,
        verdict=verdict,
        control_replacement=control_replacement,
        receipt_path=independent_verification_receipt,
        identity_transition=identity_transition,
    )


def _candidate_land_result(
    *,
    repo: Path,
    command: str,
    apply: bool,
    authorize: bool,
    expect_head: str | None,
    current_head: str,
    identity_transition: bool = False,
    candidate_head: str | None = None,
    acceptance_purpose: AcceptancePurpose = "repository",
) -> EthosResult:
    """Evaluate work-lane integration into the configured candidate role."""
    governance = repository_context(repo)
    status_payload = workspace_status(repo, include_foreign_path_scope=False)
    closeout_support = string_mapping(status_payload.get("closeout_support"))
    decision = evaluate_mutation(
        command=command,
        apply=apply,
        authorized=authorize,
        expect_head=expect_head,
        root=repo,
        current_head=current_head,
        status=None if apply else status_payload,
        acceptance_purpose=acceptance_purpose,
    )
    audit = repository_audit_after_admission(repo, decision)
    lifecycle = active_change_progress_report(repo)
    gaps = tuple(
        dict.fromkeys(
            tuple(string_sequence(audit.get("required_gaps")))
            + decision.required_gaps
            + tuple(string_sequence(lifecycle.get("required_gaps")))
        )
    )
    verdict = reduce_verdicts(
        decision.verdict,
        report_verdict(audit),
        report_verdict(lifecycle),
        required_gaps=gaps,
    )
    update: dict[str, object] = {}
    if verdict == "pass" and apply:
        update = apply_land_to_candidate(
            root=repo,
            authorized=authorize,
            expect_head=expect_head,
            admitted_decision=decision,
            identity_transition=identity_transition,
            candidate_head=candidate_head,
        )
        gaps = tuple(dict.fromkeys((*gaps, *string_sequence(update.get("required_gaps")))))
        verdict = reduce_verdicts(verdict, report_verdict(update), required_gaps=gaps)
    elif verdict == "pass":
        update = candidate_transition_readiness(
            root=repo,
            status=status_payload,
            identity_transition=identity_transition,
            candidate_head=candidate_head,
            admitted_decision=decision,
        )
        gaps = tuple(dict.fromkeys((*gaps, *string_sequence(update.get("required_gaps")))))
        verdict = reduce_verdicts(verdict, report_verdict(update), required_gaps=gaps)
    state = (
        "ready_to_land"
        if verdict == "pass" and not apply
        else "blocked"
        if verdict == "block"
        else "unknown"
        if verdict == "unknown"
        else str(update.get("state") or "landed")
    )
    if verdict == "pass" and update.get("state") == "candidate_materialization_pending":
        state = "candidate_materialization_pending"
    # Who may write the lane is answered by the step every lane write names for it.
    mutation_next_action = identity_recovery(repo, gaps) or land_next_action(
        verdict=verdict,
        gaps=gaps,
        current_head=current_head,
        apply=apply,
        root=repo,
        identity_transition=identity_transition,
        candidate_head=candidate_head,
    )
    expected_state = decision.subject.expected_state
    final_decision = admission_decision(
        subject=decision.subject,
        verdict=verdict,
        basis=DecisionBasis(
            enforcement_boundary="local_process_guard",
            identity_basis=identity_basis(),
            state_bindings=tuple(expected_state),
            evidence_boundary="current_local_observation",
            verifier_provenance="current_runner",
            time_basis="evaluation_time",
        ),
        policy_ref=f"commitment:{command}-admission",
        required_gaps=gaps,
        why=(state,) if verdict == "pass" else (),
        next_action=mutation_next_action,
    )
    return EthosResult(
        command="land",
        verdict=verdict,
        state=state,
        required_gaps=gaps,
        next_action=mutation_next_action,
        governance_context=governance,
        data={
            "repository_audit": audit,
            "openspec_lifecycle": lifecycle,
            "candidate_update": update,
            "closeout_support": closeout_support,
            # A preview states what each CI peer ran for this head; it refuses nothing for it.
            **({} if apply else {"hosted_observation": hosted_observation(repo, current_head)}),
            "mutation": mutation_envelope(
                command=command,
                apply=apply,
                authorized=authorize,
                expect_head=expect_head,
                decision=final_decision,
            ),
        },
    )


def _retag_result(
    repo: Path,
    *,
    tags: tuple[str, ...],
    original_tag: tuple[str, ...],
    apply: bool,
    authorize: bool,
    expect_plan_digest: str,
) -> EthosResult:
    """Preview, or apply under the previewed digest, one batch of mapped release re-tags."""
    parts = [item.partition("=") for item in original_tag]
    originals = {tag: oid for tag, _separator, oid in parts}
    if len(originals) != len(parts) or any(
        not (tag in tags and separator and oid) for tag, separator, oid in parts
    ):
        return EthosResult(
            command="land",
            verdict="block",
            state="blocked",
            required_gaps=("release_retag_original_tag_invalid",),
        )
    report = mapped_retag(
        repo,
        tags=tags,
        original_tags=originals,
        apply=apply,
        authorized=authorize,
        expect_plan_digest=expect_plan_digest,
    )
    return EthosResult(
        command="land",
        verdict=report["verdict"],
        state=report["state"],
        required_gaps=tuple(report["required_gaps"]),
        next_action=report["next_action"],
        data=dict(report["data"]),
    )


def land_repository(
    root: Path,
    *,
    apply: bool = False,
    authorize: bool = False,
    expect_head: str | None = None,
    candidate_head: str | None = None,
    closeout: bool = False,
    identity_transition: bool = False,
    release: bool = False,
    release_head: str = "",
    release_base: str = "",
    retag: tuple[str, ...] = (),
    original_tag: tuple[str, ...] = (),
    expect_plan_digest: str = "",
    independent_verification_receipt: Path | None = None,
    acceptance_purpose: AcceptancePurpose = "repository",
    change: str | None = None,
) -> EthosResult:
    """Preview or apply exact candidate, accepted or release integration under current policy."""
    return invoke("land", root, locals())


def _landing(*, closeout: bool) -> Callable[[LandImplementation], LandImplementation]:
    """Run a land implementation in its request's Change, on the resolved root, past the guard."""

    def decorate(implementation: LandImplementation) -> LandImplementation:
        @wraps(implementation)
        def landing(root: Path, request: LandRequest) -> EthosResult:
            with selected_change(request.change):
                repo = root.resolve()
                if profile_blocks_operation(repo, closeout=closeout):
                    return profile_failure_result("land", repo)
                return implementation(repo, request)

        return landing

    return decorate


@_landing(closeout=False)
def move_release_tags(root: Path, request: LandRequest) -> EthosResult:
    """Run `land.retag.preview` and `land.retag.apply`; only `invoke` calls it."""
    return _retag_result(
        root,
        tags=request.retag,
        original_tag=request.original_tag,
        apply=request.apply,
        authorize=request.authorize,
        expect_plan_digest=request.expect_plan_digest,
    )


@_landing(closeout=False)
def release_accepted_head(root: Path, request: LandRequest) -> EthosResult:
    """Run `land.release.preview` and `land.release.apply`; only `invoke` calls it."""
    report = promote_release(
        root,
        head=request.expect_head or "",
        previous=request.release_head,
        base=request.release_base,
        apply=request.apply,
        authorized=request.authorize,
        identity_transition=request.identity_transition,
    )
    return EthosResult(
        command="land",
        verdict=cast("Verdict", report["verdict"]),
        state=str(report["state"]),
        required_gaps=tuple(string_sequence(report["required_gaps"])),
        next_action=str(report["next_action"]),
        data=cast("dict[str, object]", report["data"]),
    )


@_landing(closeout=True)
def close_out(root: Path, request: LandRequest) -> EthosResult:
    """Run `land.closeout.preview` and `land.closeout.apply`; only `invoke` calls it."""
    legacy = _legacy_role_result(
        root, apply=request.apply, authorize=request.authorize, expect_head=request.expect_head
    )
    if legacy is not None:
        return legacy
    return _closeout_land_result(
        repo=root,
        command="closeout",
        apply=request.apply,
        authorize=request.authorize,
        expect_head=request.expect_head,
        candidate_head=request.candidate_head,
        current_head=git.current_head(root),
        independent_verification_receipt=request.independent_verification_receipt,
        identity_transition=request.identity_transition,
    )


@_landing(closeout=False)
def land_on_candidate(root: Path, request: LandRequest) -> EthosResult:
    """Run `land.preview` and `land.apply`; only `invoke` calls it."""
    return _candidate_land_result(
        repo=root,
        command="land",
        apply=request.apply,
        authorize=request.authorize,
        expect_head=request.expect_head,
        current_head=git.current_head(root),
        identity_transition=request.identity_transition,
        candidate_head=request.candidate_head,
        acceptance_purpose=request.acceptance_purpose,
    )
