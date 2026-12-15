"""Invoke product-owned gate verifiers against one exact native observation."""

import importlib
import inspect
import json
import subprocess
import traceback
from annotationlib import Format
from collections.abc import Callable
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from time import monotonic
from typing import TYPE_CHECKING
from typing import Any
from typing import cast

import ethos
from ethos.adapters.openspec.configuration import openspec_owned_skills
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.process import command_outcome
from ethos.adapters.process import command_scope
from ethos.adapters.repo.content.observation import observed_document_origins
from ethos.adapters.repo.git import current_head
from ethos.adapters.repo.git import current_tracked_head
from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.git import git_files
from ethos.adapters.repo.git_attributes import bound_received_paths
from ethos.adapters.repo.runtime.authority import execution_source_naming
from ethos.adapters.repo.runtime.authority import invoking_build_identity
from ethos.contracts.gate_providers import provider_catalog
from ethos.contracts.gate_providers import provider_target
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.verdict import Verdict
from ethos.contracts.verdict import reduce_verdicts
from ethos.contracts.verdict import report_verdict
from ethos.normalization.coercion import string_sequence
from ethos.repository.policy.quality.sources import PRODUCT_PROVIDER_SOURCE
from ethos.repository.policy.quality.sources import provider_module_sources
from ethos.result import expand_result

if TYPE_CHECKING:
    from ethos.adapters.gates.javascript.execution import NodeAttempt
    from ethos.contracts.gates import Gate
    from ethos.contracts.gates import NativeOutput


@dataclass(frozen=True, slots=True)
class NativeEvidence:
    """Original native bytes and their invocation-local source/producer custody."""

    gate: Gate
    head: str
    tree: str
    subjects: tuple[str, ...]
    output_root: str
    outputs: tuple[tuple[NativeOutput, bytes], ...]
    gaps: tuple[str, ...]
    artifact: str
    dependency_checks: tuple[tuple[NativeOutput, bytes], ...] = ()
    # The exact wheel supplied to this attempt's observers; a source checkout supplies none.
    observer_requirement: str | None = None
    # The attempt's scratch directory that the launched command names; empty when it names none.
    scratch: str = ""


@dataclass(frozen=True, slots=True)
class NativeExecution:
    """Invocation-local native output distinct from the canonical gate identity."""

    declared_identity: tuple[str, ...]
    argv: tuple[str, ...]
    cwd: Path
    exit_code: int
    stdout: str
    stderr: str
    # Preserve the invocation path: dereferencing Python changes virtual-environment semantics.
    executable: str = ""
    node_attempt: NodeAttempt | None = None
    evidence: NativeEvidence | None = None


def _ethos_result(stdout: str) -> dict[str, Any] | None:
    """Return the full ETHOS result that a command printed, or None for any other output."""
    try:
        payload = json.loads(stdout)
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict) or "command" not in payload:
        return None
    # A bounded result keeps only some of its gaps; its digest-bound detail holds them all.
    return expand_result(payload)


def classify_action_result(
    *,
    exit_code: int | None,
    stdout: str,
    timeout_gap: str | None = None,
) -> tuple[Verdict, tuple[dict[str, Any], ...]]:
    """Interpret native command output independently of execution and scheduling."""
    if exit_code != 0 or timeout_gap is not None:
        verdict: Verdict = "unknown" if timeout_gap is not None else "block"
        diagnostics = (
            ({"kind": "gate_timeout", "required_gaps": [timeout_gap]},)
            if timeout_gap is not None
            else ()
        )
        return verdict, diagnostics
    try:
        payload = _ethos_result(stdout)
    except ValueError as error:
        unread = {"kind": "ethos_result", "verdict": "unknown", "state": ""}
        return "unknown", (unread | {"required_gaps": [str(error)]},)
    if payload is None:
        return "pass", ()
    raw_verdict = payload.get("verdict")
    if not isinstance(raw_verdict, str) or raw_verdict not in {"pass", "block", "unknown"}:
        return "unknown", (
            {
                "kind": "ethos_result",
                "verdict": "unknown",
                "state": str(payload.get("state", "")),
                "required_gaps": ["ethos_result_verdict_missing_or_invalid"],
            },
        )
    required_gaps = string_sequence(payload.get("required_gaps"), drop_empty=True)
    warnings = string_sequence(payload.get("warnings"), drop_empty=True)
    diagnostic_gaps = diagnostic_gaps_for(payload.get("diagnostics"), "ethos_result")
    gaps = tuple(dict.fromkeys((*required_gaps, *diagnostic_gaps)))
    verdict = report_verdict(payload)
    if verdict == "pass":
        return verdict, ()
    warning_gaps = tuple(f"ethos_result_warning:{warning}" for warning in warnings)
    return verdict, (
        {
            "kind": "ethos_result",
            "verdict": verdict,
            "state": str(payload.get("state", "")),
            "required_gaps": list(dict.fromkeys((*gaps, *warning_gaps))),
        },
    )


def provider_reports(
    gate_id: str,
    references: tuple[str, ...],
    root: Path,
    *,
    execution: NativeExecution | None = None,
    timeout_seconds: float | None = None,
    candidate: bool = False,
    attempt_root: Callable[[], Path] | None = None,
) -> tuple[list[dict[str, object]], Verdict, tuple[dict[str, Any], ...]]:
    """Execute the same product-owned provider contract for either gate form.

    `attempt_root` makes or returns the attempt's root; only a provider that declares the
    parameter asks for it, so a run whose providers declare none makes no root.
    """
    reports: list[dict[str, object]] = []
    diagnostics: list[dict[str, Any]] = []
    verdicts: list[Verdict] = []
    deadline = monotonic() + timeout_seconds if timeout_seconds is not None else None
    for reference in references:
        started = monotonic()
        try:
            remaining = _time_left(deadline, reference, timeout_seconds)
            with command_scope(timeout_seconds=remaining):
                report = _provider_report(
                    reference,
                    root,
                    execution=execution,
                    timeout_seconds=remaining,
                    candidate=candidate,
                    attempt_root=attempt_root,
                )
                # A report that cannot be recorded fails its own provider, not the proof.
                json.dumps(report, allow_nan=False)
        except subprocess.TimeoutExpired as exc:
            # The provider did not decide, as a command gate's exit 124 does not.
            reports.append({"provider": reference, "report": {"verdict": "unknown"}})
            verdicts.append("unknown")
            diagnostics.append(
                {
                    **command_outcome(exc),
                    "kind": "gate_timeout",
                    "provider": reference,
                    "timeout_seconds": timeout_seconds or exc.timeout,
                    "elapsed_seconds": monotonic() - started,
                    "required_gaps": [f"gate_timeout:{gate_id}"],
                }
            )
            continue
        except Exception as exc:
            verdict, gaps = failure_part(
                exc,
                class_gap=f"gate_provider_error:{gate_id}:{reference}",
                timeout_gap=f"gate_timeout:{gate_id}",
            )
            verdicts.append(verdict)
            diagnostics.append(
                {
                    **command_outcome(exc),
                    "kind": "gate_provider_error",
                    "provider": reference,
                    **failure_evidence(exc),
                    "required_gaps": list(gaps),
                }
            )
            continue
        reports.append({"provider": reference, "report": dict(report)})
        if deadline is not None and monotonic() >= deadline:
            # A report that arrived after its deadline decides nothing; it stays as evidence.
            verdicts.append("unknown")
            diagnostics.append(
                {
                    "kind": "gate_timeout",
                    "provider": reference,
                    "timeout_seconds": timeout_seconds,
                    "elapsed_seconds": monotonic() - started,
                    "required_gaps": [f"gate_timeout:{gate_id}"],
                }
            )
            continue
        gaps = string_sequence(report.get("required_gaps"), drop_empty=True)
        warnings = string_sequence(report.get("warnings"), drop_empty=True)
        warning_gaps = tuple(
            f"gate_provider_warning:{gate_id}:{reference}:{warning}" for warning in warnings
        )
        diagnostic_gaps = diagnostic_gaps_for(
            report.get("diagnostics"), f"gate_provider_diagnostic:{gate_id}:{reference}"
        )
        provider_gaps = tuple(dict.fromkeys((*gaps, *warning_gaps, *diagnostic_gaps)))
        verdict = reduce_verdicts(
            report_verdict(report), report_verdict({**report, "required_gaps": provider_gaps})
        )
        if verdict == "block" and not provider_gaps:
            provider_gaps = (f"gate_provider_blocked:{gate_id}:{reference}",)
        elif verdict == "unknown" and not provider_gaps:
            provider_gaps = (f"gate_provider_unknown:{gate_id}:{reference}",)
        verdicts.append(verdict)
        if verdict != "pass":
            diagnostics.append(
                {
                    "kind": "gate_provider",
                    "provider": reference,
                    "verdict": verdict,
                    "required_gaps": list(provider_gaps),
                }
            )
    verdict = reduce_verdicts(*verdicts) if len(verdicts) == len(references) else "block"
    return reports, verdict, (*diagnostics, *_legacy_notes(references))


def _legacy_notes(references: tuple[str, ...]) -> tuple[dict[str, str], ...]:
    """Name the catalog ID to declare for each legacy name; a note decides nothing."""
    legacy = provider_catalog()[1]
    return tuple(
        {
            "severity": "note",
            "code": "gate_provider_legacy_name",
            "message": f"gate_provider_legacy_name; next: declare {legacy[name]} for {name}",
        }
        for name in references
        if name in legacy
    )


def failure_part(
    error: Exception, *, class_gap: str, timeout_gap: str
) -> tuple[Verdict, tuple[str, ...]]:
    """Classify one contained failure: a timeout is unknown, a decision keeps its own, else block.

    Any other error carries the seam's class gap alone: its message is evidence, not a gap.
    """
    if isinstance(error, subprocess.TimeoutExpired):
        return "unknown", (timeout_gap,)
    if isinstance(error, OutcomeError):
        verdict = "block" if error.outcome.verdict == "pass" else error.outcome.verdict
        return verdict, tuple(dict.fromkeys((class_gap, *error.outcome.gaps)))
    return "block", (class_gap,)


def failure_evidence(error: BaseException) -> dict[str, str]:
    """Name one contained failure by its type, message and raising frame."""
    frames = traceback.extract_tb(error.__traceback__)
    frame = (
        {
            "frame": f"{'/'.join(Path(frames[-1].filename).parts[-2:])}:{frames[-1].lineno}"
            f" in {frames[-1].name}"
        }
        if frames
        else {}
    )
    return {"error": f"{type(error).__name__}: {error}", **frame}


def _time_left(deadline: float | None, reference: str, bound: float | None) -> float | None:
    """Return a provider's remaining time, raising the native timeout once its deadline passed."""
    if deadline is None:
        return None
    if (remaining := deadline - monotonic()) <= 0:
        raise subprocess.TimeoutExpired(reference, bound or 0)
    return remaining


def diagnostic_gaps_for(value: object, prefix: str) -> tuple[str, ...]:
    """Promote adverse provider diagnostics without treating notes as failures."""
    if isinstance(value, Mapping):
        value = (value,)
    if not isinstance(value, (list, tuple)):
        return ()
    gaps = []
    for item in value:
        if not isinstance(item, Mapping):
            continue
        severity = str(item.get("severity", "")).lower()
        if severity not in {"warning", "error"}:
            continue
        message = str(item.get("message") or item.get("code") or severity)
        gaps.append(f"{prefix}:{severity}:{message}")
    return tuple(gaps)


def _provider_report(
    reference: str,
    root: Path,
    *,
    execution: NativeExecution | None = None,
    timeout_seconds: float | None = None,
    candidate: bool = False,
    attempt_root: Callable[[], Path] | None = None,
) -> Mapping[str, object]:
    module_name, _, attribute = provider_target(reference).partition(":")
    provider = getattr(importlib.import_module(module_name), attribute)
    # A provider declares only the parameters this router may pass. Its annotations are read as
    # forward references: a name imported only for type checking is unresolved at run time, and
    # evaluating it would refuse a provider that Python 3.14 loads and runs perfectly well.
    parameters = inspect.signature(provider, annotation_format=Format.FORWARDREF).parameters
    kwargs: dict[str, object] = {}
    if "attempt_root" in parameters:
        # The provider calls it where it opens its directory: declaring the parameter is not a
        # reason to make a root, and most runs of a prose or configuration gate make none.
        kwargs["attempt_root"] = attempt_root
    if "candidate" in parameters:
        kwargs["candidate"] = candidate
    if "current_head" in parameters:
        kwargs["current_head"] = current_head(root)
    if "retained_origins" in parameters:
        kwargs["retained_origins"] = observed_document_origins(root)
    if "received_documents" in parameters:
        # The same marks the audit and the docs-registry gate read, asked of the same owner: the
        # schemas report judges the ceiling of each page, so a marked page must get one answer.
        kwargs["received_documents"] = bound_received_paths(root)
    if "tracked_documents" in parameters:
        # The same page set that report judges, for the same reason: a page the audit counts and
        # the gate skips is one tree with two answers.
        kwargs["tracked_documents"] = tuple(git_files(root, "*.md"))
    if "openspec_skills" in parameters:
        kwargs["openspec_skills"] = openspec_owned_skills(root)
    if execution is not None and "execution" in parameters:
        kwargs["execution"] = execution
    if timeout_seconds is not None and "timeout_seconds" in parameters:
        kwargs["timeout_seconds"] = timeout_seconds
    value = provider(root, **kwargs)
    if not isinstance(value, Mapping):
        message = f"gate provider must return a mapping: {reference}"
        raise TypeError(message)
    return cast("Mapping[str, object]", value)


def assert_provider_execution_source(root: Path, gates: tuple[Gate, ...]) -> None:
    """Reject candidate-bound checks running from a different implementation before effects."""
    bound = tuple(
        (gate.id, reference)
        for gate in gates
        for reference, relative in provider_module_sources(gate)
        if not relative.startswith(PRODUCT_PROVIDER_SOURCE) and (root / relative).is_file()
    )
    package = Path(ethos.__file__).resolve()
    if not bound or package == (root / "src/ethos/__init__.py").resolve():
        return
    required_commit = ""
    running_commit = ""
    try:
        identity = invoking_build_identity()
        running_commit = identity.source_commit
        required_commit = current_tracked_head(root)
        if required_commit == running_commit and current_tree(root, required_commit) == (
            identity.source_tree
        ):
            return
    except OSError, RuntimeError, ValueError, subprocess.SubprocessError:
        pass
    gate_id, reference = bound[0]
    message = f"gate_provider_source_mismatch:{gate_id}:{reference}"
    raise ProcessExecutionError(
        message,
        reason="candidate_provider_execution_requires_matching_source",
        cwd=str(root),
        observation={
            "runner_module_path": str(package),
            **execution_source_naming(required_commit, running_commit),
            "required_gaps": [f"gate_provider_source_mismatch:{name}:{ref}" for name, ref in bound],
        },
    )
