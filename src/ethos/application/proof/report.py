"""Project proof scope, executed checks, compact context and next actions for readers."""

import json
import sys
from typing import TYPE_CHECKING
from typing import cast

import ethos.adapters.mutation.remediation.guidance as remediation
from ethos.adapters.admission.current.resolution import CurrentResolution
from ethos.contracts.codes.gaps import repair_for
from ethos.contracts.operations.prove import ProofRequest
from ethos.contracts.verdict import report_verdict
from ethos.normalization.coercion import string_sequence
from ethos.result import EthosResult
from ethos.result import output_excerpt

if TYPE_CHECKING:
    from ethos.adapters.gates.runner import ActionRunResult
    from ethos.contracts.plan import TransitionPlan
    from ethos.contracts.verdict import Verdict

KNOWN_PROOF_SCOPES = frozenset(
    {"repository", "change", "proof-kernel", "code", "docs", "openspec", "quality"}
)


def proof_scope_binding(scope: str) -> dict[str, object]:
    """Return the proof-scope binding for command payloads."""
    normalized = " ".join(scope.split()) or "repository"
    known = normalized in KNOWN_PROOF_SCOPES
    return {
        "scope": normalized,
        "accepted": known,
        "known": known,
        "known_scopes": sorted(KNOWN_PROOF_SCOPES),
        "semantics": "repository is terminal readiness; other scopes are focused evidence",
        "required_gaps": [] if known else [f"unknown_proof_scope:{normalized}"],
    }


def report_gate_progress(
    plan: TransitionPlan, action_id: str, result: ActionRunResult | None = None
) -> None:
    """Flush diagnostic execution events without turning them into proof evidence."""
    event: dict[str, object] = {
        "event": "gate_scheduled" if result is None else "gate_completed",
        "head": plan.facts["head"],
        "plan_digest": plan.digest,
        "action_id": action_id,
        "satisfies_repository_proof": False,
    }
    if result is not None:
        event.update(
            verdict=result.verdict,
            exit_code=result.exit_code,
            started_after_seconds=result.started_after_seconds,
            duration_seconds=result.duration_seconds,
            timeout_seconds=result.timeout_seconds,
            timeout_source=result.timeout_source,
            diagnostics=list(result.diagnostics),
        )
        if result.verdict != "pass":
            event.update(stdout=result.stdout, stderr=result.stderr)
    sys.stderr.write(json.dumps(event, sort_keys=True, default=str) + "\n")
    sys.stderr.flush()


def summarize_checks(checks: list[dict[str, object]]) -> list[dict[str, object]]:
    """Project proof checks without embedding diagnostic payloads in command output.

    A gate that did not pass keeps a bounded excerpt of the output that names its cause, under
    `failure_output`, so a reader learns why without the result holding the full streams. A gate
    that passed keeps none.
    """
    summaries: list[dict[str, object]] = []
    for check in checks:
        summary: dict[str, object] = {
            "action_id": check["action_id"],
            "command": check["command"],
            "exit_code": check["exit_code"],
            "verdict": check["verdict"],
            "evidence_class": check["evidence_class"],
            "trust_bearing": check["trust_bearing"],
            "diagnostic_count": len(cast("list[object]", check["diagnostics"])),
            "started_after_seconds": check.get("started_after_seconds"),
            "duration_seconds": check.get("duration_seconds"),
            "executable": check.get("executable", ""),
            "supplier": check.get("supplier", ""),
        }
        if check["verdict"] != "pass" and any(
            check.get(name) is not None for name in ("exit_code", "started_after_seconds")
        ):
            summary["failure_output"] = output_excerpt(check.get("stdout"), check.get("stderr"))
        summaries.append(summary)
    return summaries


def compact_proof_context(
    audit: dict[str, object], lifecycle: dict[str, object]
) -> dict[str, object]:
    """Project bounded audit and lifecycle summaries without their full evidence bodies."""
    audit_openspec = cast("dict[str, object]", audit.get("openspec") or {})
    closure = cast("dict[str, object]", audit.get("semantic_closure") or {})
    lifecycle_summary = cast("dict[str, object]", lifecycle.get("summary") or {})
    lifecycle_change_count = lifecycle_summary.get("change_count")
    return {
        "audit": {
            "verdict": report_verdict(audit),
            "mode": str(audit.get("mode") or ""),
            "openspec_mode": str(audit_openspec.get("mode") or ""),
            "required_gap_count": len(string_sequence(audit.get("required_gaps"))),
            "semantic_closure_gaps": list(string_sequence(closure.get("required_gaps"))),
        },
        "openspec_lifecycle": {
            "verdict": report_verdict(lifecycle),
            "change": str(lifecycle.get("change") or ""),
            "schema_name": str(lifecycle.get("schema_name") or ""),
            "change_count": (
                lifecycle_change_count if isinstance(lifecycle_change_count, int) else 0
            ),
            "required_gaps": list(string_sequence(lifecycle.get("required_gaps"))),
        },
    }


def name_unrun_gates(result: EthosResult, options: ProofRequest) -> EthosResult:
    """Name the selected gates that a refusal before the first gate left unrun."""
    if result.verdict == "pass" or not (options.execute and options.gate):
        return result
    unrun = {"executed": False, "not_run": list(options.gate)}
    return result.replace(data={**result.data, **unrun})


def plan_refused_result(plan: TransitionPlan, gate: tuple[str, ...]) -> EthosResult:
    """Return the refusal of a plan that was not admitted, with its gaps' remediation."""
    gaps = plan.required_gaps or ("plan_not_admitted",)
    return EthosResult(
        command="prove",
        verdict=plan.verdict,
        state="gapped",
        required_gaps=gaps,
        next_action=plan_next_action(gate, gaps),
        data=remediation.remediation_data(gaps),
    )


def plan_next_action(gate: tuple[str, ...], gaps: tuple[str, ...]) -> str:
    """Route a focused plan refused only for axes it did not select to the full proof.

    Otherwise the next action is the gap's stated repair, then the generic sentence.
    """
    if gate and gaps and all(gap.startswith("quality_obligation_unproven:") for gap in gaps):
        return "ethos prove --execute --json"
    return gap_remedy(gaps) or "repair the Commitment or repository facts"


def proof_next_action(
    *,
    options: ProofRequest,
    result_state: str,
    gaps: tuple[str, ...] = (),
    preview: str = "",
) -> str:
    """Return the next public lifecycle command for one proof outcome.

    A full proof's preview that is gapped only for not executing takes what its start names.
    """
    if preview and not options.execute and gaps == ("full_proof_requires_execute",):
        return preview
    if result_state == "proven":
        focused = bool(options.gate) or proof_scope_binding(options.scope)["scope"] != "repository"
        return "ethos prove --json" if focused else "ethos land"
    if result_state == "ready":
        return "ethos prove --execute"
    return gap_remedy(gaps) or "ethos plan --changed --json"


def gap_remedy(gaps: tuple[str, ...]) -> str:
    """Return the first remedy the remediation table or the gap registry states, if any."""
    hint = next((str(hint["next_action"]) for hint in remediation.remediation_for_gaps(gaps)), "")
    return hint or (repair_for(gaps[0]) if gaps else "")


def refusal_result(
    resolution: CurrentResolution,
    audit: dict[str, object],
    audit_verdict: Verdict,
    *,
    head_gaps: tuple[str, ...],
) -> EthosResult:
    """Name the first failing observation of a proof that does not reach its plan."""
    unresolved = resolution.verdict != "pass"
    audit_failed = audit_verdict != "pass"
    audit_gaps = tuple(string_sequence(audit.get("required_gaps"))) or (
        "repository_audit_not_passed",
    )
    refused_gaps = (
        resolution.required_gaps if unresolved else audit_gaps if audit_failed else head_gaps
    )
    verdict = resolution.verdict if unresolved else audit_verdict if audit_failed else "block"
    next_action = (
        resolution.next_action
        if unresolved
        else str(audit.get("next_action") or "repair the reported repository policy")
        if audit_failed
        else "ethos plan --changed --json"
    )
    return EthosResult(
        command="prove",
        verdict=verdict,
        state="gapped",
        required_gaps=refused_gaps,
        next_action=next_action,
        user_decision_required=resolution.user_decision_required if unresolved else False,
        data=remediation.remediation_data(refused_gaps),
    )
