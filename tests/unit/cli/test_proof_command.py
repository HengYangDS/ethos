"""Preserve proof resolution failures and reuse one resolved repository context."""

from contextlib import contextmanager
from datetime import UTC
from datetime import datetime
from functools import partial
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

import ethos.application.proof.operation as proof_operation
import ethos.surface.cli.catalog as proof_cli
from ethos.adapters.admission.current.resolution import CurrentResolution
from ethos.adapters.admission.current.resolution import CurrentScope
from ethos.adapters.gates.proof_slot import SlotAdmission
from ethos.adapters.mutation.remediation.guidance import remediation_for_gaps
from ethos.application.proof.start import ProofStart
from ethos.contracts.codes.gaps import repair_for
from ethos.contracts.operations.prove import ProofRequest
from ethos.contracts.outcome import Outcome
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.plan import PlanNode
from ethos.contracts.plan import compile_plan
from ethos.contracts.semantic import Facts
from ethos.repository.paradigm.parameters import repository_parameters
from tests.support.proof import conformant_proof_checks
from tests.support.semantic import attestation_fixture
from tests.support.semantic import commitment_fixture

if TYPE_CHECKING:
    from pathlib import Path

_REPAIR = "repair the Commitment or repository facts"
_prove = partial(proof_cli.run, "prove")


def _plan(*, gap: str = "", gaps: tuple[str, ...] = ()):
    commitment = commitment_fixture(
        id="repository:proof-command", acceptance=("acceptance:fixture",)
    )
    return compile_plan(
        commitment,
        Facts(
            repository=commitment.id,
            head="a" * 40,
            tree="b" * 40,
            observed_at=datetime.now(UTC),
            values={},
        ),
        (PlanNode(id="gate", kind="check", command=("gate",)),),
        policy={
            "gates": [
                {
                    "id": "gate",
                    "kind": "test",
                    "command": ["gate"],
                    "trust_bearing": True,
                    "evidence_class": "test",
                }
            ]
        },
        required_gaps=((gap,) if gap else ()) + gaps,
    )


def _check(*, verdict: str = "pass", trust_bearing: bool = True) -> dict[str, object]:
    return conformant_proof_checks(_plan())[0] | {
        "exit_code": 0 if verdict != "unknown" else None,
        "verdict": verdict,
        "trust_bearing": trust_bearing,
    }


def _attestation(verdict: str = "pass"):
    return attestation_fixture(
        predicate="proof:repository",
        verifier="agent:test:proof-command",
        subject="repository:proof-command",
        issued_at=datetime(2026, 1, 1, tzinfo=UTC),
        verdict=verdict,
        payload_kind="proof:repository",
        payload_body={"artifact": {"path": "artifact.json", "sha256": "sha256:" + "d" * 64}},
        commitment_digest="a" * 64,
    )


def _options(**updates: object) -> ProofRequest:
    values = {
        "objective": "ethos proof",
        "scope": "repository",
        "execute": False,
        "gate": (),
        "full": False,
        "change": None,
        "expect_head": None,
        "host": False,
        "probe": False,
    }
    values.update(updates)
    return ProofRequest.model_validate(values)


def _arrange(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    *,
    plan=None,
    checks: tuple[dict[str, object], ...] = (),
    runs_ok: bool = True,
    audit=None,
):
    emitted = []
    repo = tmp_path / "repo"
    repo.mkdir()
    selected_plan = plan or _plan()
    audit = audit or {
        "verdict": "pass",
        "mode": "repository",
        "governance_context": {"contract": "governed_repository"},
        "required_gaps": [],
        "openspec": {"mode": "shape"},
    }
    lifecycle = {
        "verdict": "pass",
        "change": "",
        "schema_name": "",
        "required_gaps": [],
        "summary": {"change_count": 0},
    }
    commitment = commitment_fixture(id="change:proof-command", acceptance=("acceptance:fixture",))
    binding = CurrentResolution(
        verdict="pass", authority=None, commitment=commitment, scope=CurrentScope(("changed.py",))
    )
    monkeypatch.setattr(proof_cli, "resolve_root", lambda _root: repo)
    monkeypatch.setattr(proof_operation, "_proof_preflight", lambda **_kwargs: None)
    monkeypatch.setattr(
        proof_operation,
        "_proof_context",
        lambda *_args, **_kwargs: ("a" * 40, audit, binding, lifecycle),
    )
    monkeypatch.setattr(proof_operation, "proof_plan", lambda *_args, **_kwargs: selected_plan)
    monkeypatch.setattr(
        proof_operation, "run_plan_checks", lambda **_kwargs: (list(checks or (_check(),)), runs_ok)
    )
    monkeypatch.setattr(proof_operation, "full_proof_start", lambda *_args, **_kwargs: ProofStart())
    monkeypatch.setattr(proof_cli, "emit", lambda result, **_kwargs: emitted.append(result))
    return repo, emitted


@pytest.mark.parametrize("verdict", ["block", "unknown"])
def test_invalid_common_audit_stops_before_check_execution(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, verdict: str
) -> None:
    """Known governance failure prevents spending work or minting proof first."""
    audit = {
        "verdict": verdict,
        "required_gaps": ["protected_branches_policy_missing"],
        "next_action": "repair declared protected roles",
    }
    repo, emitted = _arrange(monkeypatch, tmp_path, audit=audit)

    def unexpected(**_kwargs):
        pytest.fail("checks must not execute after failed common admission")

    monkeypatch.setattr(proof_operation, "run_plan_checks", unexpected)
    _prove(_options(execute=True), root=repo, json_output=True)
    assert emitted[-1].verdict == verdict
    assert emitted[-1].required_gaps == ("protected_branches_policy_missing",)
    assert emitted[-1].next_action == "repair declared protected roles"


@pytest.mark.parametrize(
    ("case", "expected_gap", "next_action"),
    [
        ("plan-error", "proof_plan_invalid", "ethos plan --changed --json"),
        ("plan-blocked", "plan_gap", _REPAIR),
        ("runner-error", "proof_plan_head_missing", "ethos plan --changed --json"),
    ],
)
def test_prove_fail_closed_before_result_compilation(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, case: str, expected_gap: str, next_action: str
) -> None:
    plan = _plan(gap="plan_gap") if case == "plan-blocked" else _plan()
    _repo, emitted = _arrange(monkeypatch, tmp_path, plan=plan)
    if case != "plan-blocked":
        target = "proof_plan" if case == "plan-error" else "run_plan_checks"
        monkeypatch.setattr(proof_operation, target, Mock(side_effect=ValueError(expected_gap)))

    _prove({}, root=tmp_path, json_output=True)

    assert emitted[-1].required_gaps == (expected_gap,)
    assert emitted[-1].next_action == next_action


@pytest.mark.parametrize(
    ("gate", "gaps", "next_action"),
    [
        (
            ("gate",),
            ("quality_obligation_unproven:static-analysis",),
            "ethos prove --execute --json",
        ),
        ((), ("quality_obligation_unproven:static-analysis",), ""),
        (("gate",), ("quality_obligation_unproven:behavior", "plan_gap"), ""),
    ],
)
def test_a_focused_plan_refused_for_unselected_axes_names_the_full_proof(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    gate: tuple[str, ...],
    gaps: tuple[str, ...],
    next_action: str,
) -> None:
    """Only axes a focused selection left out route to the proof that selects every axis."""
    _repo, emitted = _arrange(monkeypatch, tmp_path, plan=_plan(gaps=gaps))

    _prove(_options(gate=gate), root=tmp_path, json_output=True)

    hint = remediation_for_gaps(gaps)
    expected = next_action or str(hint[0]["next_action"])
    assert (emitted[-1].required_gaps, emitted[-1].next_action) == (gaps, expected)


def test_prove_preserves_nonpassing_current_resolution_without_planning(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _repo, emitted = _arrange(monkeypatch, tmp_path)
    resolution = CurrentResolution(
        verdict="block",
        authority=None,
        commitment=None,
        scope=CurrentScope(()),
        required_gaps=("invocation_actor_missing:work/feature",),
        next_action="rerun the command with --actor <your own identity>",
        user_decision_required=True,
    )
    monkeypatch.setattr(
        proof_operation,
        "_proof_context",
        lambda *_args, **_kwargs: (
            "a" * 40,
            {"verdict": "pass", "required_gaps": []},
            resolution,
            {},
        ),
    )
    monkeypatch.setattr(
        proof_operation,
        "proof_plan",
        Mock(
            side_effect=AssertionError(
                "proof planning must not run after current resolution blocks"
            )
        ),
    )

    _prove({}, root=tmp_path, json_output=True)

    result = emitted[-1]
    assert result.verdict == resolution.verdict
    assert result.required_gaps == resolution.required_gaps
    assert result.next_action == resolution.next_action
    assert result.user_decision_required is resolution.user_decision_required


def test_prove_does_not_replace_unexpected_resolution_failure(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(proof_cli, "resolve_root", lambda _root: tmp_path)
    monkeypatch.setattr(proof_operation, "_proof_preflight", lambda **_kwargs: None)
    monkeypatch.setattr(
        proof_operation.status_domain,
        "audit_for_root",
        lambda *_args, **_kwargs: {"verdict": "pass", "required_gaps": []},
    )
    monkeypatch.setattr(
        proof_operation,
        "workspace_status_observation",
        lambda *_args, **_kwargs: ({"head": "a" * 40, "branch": "dev", "role": "accepted"}, None),
    )
    monkeypatch.setattr(
        proof_operation,
        "resolve_current_resolution",
        Mock(side_effect=ValueError("resolution_failed")),
    )

    with pytest.raises(ValueError, match=r"^resolution_failed$"):
        _prove({}, root=tmp_path, json_output=True)


@pytest.mark.parametrize(
    ("case", "options", "check", "expected_gap"),
    [
        ("ready", _options(), _check(), ""),
        ("full-dry", _options(full=True), _check(), "full_proof_requires_execute"),
        ("head-drift", _options(expect_head="0" * 40), _check(), "expected_head_mismatch"),
        ("scope", _options(scope="novel"), _check(), "unknown_proof_scope:novel"),
        ("gate-failed", _options(execute=True), _check(verdict="block"), "gate_failed:gate"),
        ("gate-unknown", _options(execute=True), _check(verdict="unknown"), "gate_unknown:gate"),
        (
            "trust",
            _options(execute=True),
            _check(trust_bearing=False),
            "trust_bearing_proof_missing",
        ),
    ],
)
def test_prove_result_matrix(monkeypatch, tmp_path, case, options, check, expected_gap) -> None:
    """Each native outcome determines one state and one actionable continuation."""
    _repo, emitted = _arrange(monkeypatch, tmp_path, checks=(check,))
    monkeypatch.setattr(
        proof_operation,
        "issue_proof_attestation",
        lambda _repo, payload: _attestation(str(payload["verdict"])),
    )
    _prove(options, root=tmp_path, json_output=True)
    result = emitted[-1]
    assert result.state == ("gapped" if expected_gap else "ready")
    assert ("environment" in result.summary) is options.execute
    assert (expected_gap in result.required_gaps) is bool(expected_gap)
    assert result.next_action == (
        (repair_for(expected_gap) or "ethos plan --changed --json")
        if expected_gap
        else "ethos prove --execute"
    )
    assert result.data["expected_head"]["matches"] is (case != "head-drift")


def test_prove_emits_the_carried_verdict_cause_and_remedy(monkeypatch, tmp_path) -> None:
    """An issuance refusal reaches the result with its own verdict class, causes and remedy."""
    _repo, emitted = _arrange(monkeypatch, tmp_path, checks=(_check(verdict="unknown"),))
    timed = Outcome.part("unknown", "gate_unknown:gate", ("gate_timeout:gate",), subject="gate")
    monkeypatch.setattr(
        proof_operation, "issue_proof_attestation", Mock(side_effect=OutcomeError(timed))
    )
    _prove(_options(execute=True), root=tmp_path, json_output=True)
    result = emitted[-1]
    assert (result.verdict, result.state, result.required_gaps) == ("unknown", "gapped", timed.gaps)
    assert result.to_dict()["diagnostics"] == list(timed.causes)
    assert "timeout_seconds" in result.next_action


@pytest.mark.parametrize("focused", [False, True])
def test_prove_persists_pass_and_routes_the_next_public_command(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, *, focused: bool
) -> None:
    _repo, emitted = _arrange(monkeypatch, tmp_path)
    persisted = []
    monkeypatch.setattr(
        proof_operation, "issue_proof_attestation", lambda *_args, **_kwargs: _attestation()
    )
    monkeypatch.setattr(
        proof_operation,
        "persist_proof_attestation",
        lambda *args, **_kwargs: persisted.append(args),
    )
    options = _options(execute=True, gate=("gate",) if focused else ())

    _prove(options, root=tmp_path, json_output=True)

    result = emitted[-1]
    assert result.state == "proven"
    assert result.next_action == ("ethos prove --json" if focused else "ethos land")
    assert result.data["artifact_reference"]["path"] == "artifact.json"
    assert len(persisted) == 1


@pytest.mark.parametrize("boundary", ["issuance", "persistence"])
def test_prove_reports_failed_evidence_boundary_once(monkeypatch, tmp_path, boundary) -> None:
    """Issuance failure emits once; failed persistence reissues a blocked result."""
    _repo, emitted = _arrange(monkeypatch, tmp_path)
    issued = []

    def issue(_repo, payload):
        issued.append(payload)
        return _attestation(str(payload["verdict"]))

    monkeypatch.setattr(proof_operation, "issue_proof_attestation", issue)
    target, error, expected = (
        ("issue_proof_attestation", "proof_binding_invalid", "proof_binding_invalid")
        if boundary == "issuance"
        else (
            "persist_proof_attestation",
            "collision",
            "proof_attestation_persistence_failed:collision",
        )
    )
    monkeypatch.setattr(proof_operation, target, Mock(side_effect=ValueError(error)))
    _prove(_options(execute=True), root=tmp_path, json_output=True)
    assert len(emitted) == 1
    assert emitted[0].state == "gapped"
    assert emitted[0].required_gaps == (expected,)
    assert [payload["verdict"] for payload in issued] == (
        [] if boundary == "issuance" else ["pass", "block"]
    )


def test_compact_and_detailed_proof_preserve_the_same_observed_meaning(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A presentation choice cannot drop coordinates, checks or lifecycle identity."""
    _repo, emitted = _arrange(monkeypatch, tmp_path)
    _prove(_options(expect_head="a" * 40), root=tmp_path, json_output=True)
    compact = emitted[-1]
    _prove(_options(expect_head="a" * 40, gate=("gate",)), root=tmp_path, json_output=True)
    detailed = emitted[-1]
    assert compact.state == detailed.state == "ready"
    assert compact.data["boundary"] == "repository"
    assert detailed.data["boundary"] == "focused"
    assert compact.data["changed_path_count"] == len(detailed.data["changed_paths"]) == 1
    assert compact.data["gate_ids"] == ("gate",)
    for key in ("scope", "scope_binding", "host_probe", "checks", "expected_head", "attestation"):
        assert compact.data[key] == detailed.data[key], key
    assert detailed.data["expected_head"]["current"] == "a" * 40
    assert detailed.data["checks"][0]["action_id"] == "gate"
    assert compact.data["checks"][0]["duration_seconds"] is None
    assert compact.data["checks"][0]["started_after_seconds"] is None
    assert "transition_plan" not in compact.data
    assert detailed.data["transition_plan"]["facts"]["head"] == "a" * 40


@pytest.mark.parametrize("openspec", [False, True])
def test_prove_compiles_one_shared_repository_and_openspec_context(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, *, openspec: bool
) -> None:
    emitted = []
    scope = CurrentScope(("a.py",))
    commitment = commitment_fixture(id="change:proof-command", acceptance=("acceptance:fixture",))
    lifecycle = {
        "verdict": "pass",
        "change": "proof-command",
        "schema_name": "spec-driven",
        "required_gaps": [],
        "summary": {"change_count": 1},
    }
    binding = CurrentResolution(
        verdict="pass",
        authority=None,
        commitment=commitment,
        scope=scope,
        openspec=lifecycle if openspec else {},
    )
    audit = {
        "verdict": "pass",
        "mode": "repository",
        "governance_context": {"contract": "governed_repository"},
        "required_gaps": [],
        "openspec": {"mode": "deep"},
    }
    status = {"head": "a" * 40, "branch": "dev", "role": "accepted"}
    authority = object()
    monkeypatch.setattr(proof_cli, "resolve_root", lambda _root: tmp_path)
    monkeypatch.setattr(proof_operation, "_proof_preflight", lambda **_kwargs: None)

    def audit_once(_root, **kwargs):
        assert kwargs["openspec"] == (
            lifecycle
            if openspec
            else {"verdict": "pass", "state": "not_applicable", "required_gaps": []}
        )
        return audit

    monkeypatch.setattr(proof_operation.status_domain, "audit_for_root", audit_once)
    monkeypatch.setattr(
        proof_operation,
        "workspace_status_observation",
        lambda *_args, **_kwargs: (status, authority),
    )

    def resolve(*_args, **kwargs):
        assert kwargs["status"] is status
        assert kwargs["authority"] is authority
        assert kwargs["change"] is None
        assert kwargs["changed"] is True
        return binding

    monkeypatch.setattr(proof_operation, "resolve_current_resolution", resolve)

    def compile_plan(*_args, **kwargs):
        assert kwargs["resolution"] is binding
        return _plan()

    monkeypatch.setattr(proof_operation, "proof_plan", compile_plan)
    monkeypatch.setattr(proof_operation, "run_plan_checks", lambda **_kwargs: ([_check()], True))
    monkeypatch.setattr(proof_operation, "full_proof_start", lambda *_args, **_kwargs: ProofStart())
    monkeypatch.setattr(proof_cli, "emit", lambda result, **_kwargs: emitted.append(result))

    _prove(_options(full=True), root=tmp_path, json_output=True)

    assert emitted[-1].data["changed_paths"] == ("a.py",)
    observed = emitted[-1].data["openspec_lifecycle"]
    assert observed.get("state") == (None if openspec else "not_applicable")
    assert observed.get("change") == ("proof-command" if openspec else None)


def test_a_full_proof_admits_its_tests_only_after_readiness(monkeypatch, tmp_path) -> None:
    """Readiness runs before admission and tests inside it; the result reports wait and values."""
    _repo, emitted = _arrange(monkeypatch, tmp_path)
    order: list[str] = []

    @contextmanager
    def admitted(_root, *, head, earlier):
        received.append(earlier)
        order.append(f"admitted:{head}")
        yield SlotAdmission(waited_seconds=4.0, load=3.0, limit=9.0)
        order.append("released")

    def gates(*, admission, **_kwargs):
        sampled.append(len(order))
        order.append("readiness")
        with admission():
            order.append("gates")
        return [_check()], True

    sampled: list[int] = []
    received: list[tuple[float, float | None]] = []
    monkeypatch.setattr(proof_operation, "host_load", lambda: sampled.append(-1) or 3.0)
    monkeypatch.setattr(proof_operation, "admitted_full_proof", admitted)
    monkeypatch.setattr(proof_operation, "run_plan_checks", gates)
    monkeypatch.setattr(
        proof_operation, "issue_proof_attestation", lambda *_a, **_k: _attestation()
    )
    monkeypatch.setattr(proof_operation, "persist_proof_attestation", lambda *_a, **_k: None)

    binding = tmp_path / "binding"
    (binding / ".ethos").mkdir(parents=True)
    reason = 'reasons = { gate_seconds = "release tests run 580 seconds" }'
    rules = f"[paradigm.timeout]\ngate_seconds = 1200\n{reason}\n"
    (binding / ".ethos/rules.toml").write_text(rules)
    with repository_parameters(binding):
        _prove(_options(execute=True, full=True), root=tmp_path, json_output=True)

    assert sampled == [-1, 0], "the load is read once, before the readiness gates start"
    assert [load for _at, load in received] == [3.0], "admission gets that one sample"
    assert order == ["readiness", f"admitted:{'a' * 40}", "gates", "released"]
    assert emitted[-1].data["admission"] == {"waited_seconds": 4.0, "load": 3.0, "limit": 9.0}
    (deviation,) = emitted[-1].data["parameter_deviations"]
    assert dict(deviation) == {
        "parameter": "timeout.gate_seconds",
        "value": 1200,
        "default": 600,
        "reason": "release tests run 580 seconds",
    }


@pytest.mark.parametrize(
    ("gap", "next_action"),
    [
        ("proof_admission_contended", "ethos plan --changed --json"),
        (
            "candidate_base_stale",
            f"ethos lane refresh-base --apply --authorize --expect-head {'a' * 40} --json",
        ),
    ],
)
def test_ended_admission_runs_no_test_gate_and_records_nothing(
    monkeypatch, tmp_path, gap, next_action
) -> None:
    """Admission that ends a proof leaves its gap, the repair step and no Attestation."""
    _repo, emitted = _arrange(monkeypatch, tmp_path)

    @contextmanager
    def ended(_root, **_head):
        raise ValueError(gap)
        yield

    def gates(*, admission, **_kwargs):
        with admission():
            pytest.fail("a test gate ran after admission ended the proof")
        return [_check()], True

    issued = Mock()
    monkeypatch.setattr(proof_operation, "admitted_full_proof", ended)
    monkeypatch.setattr(proof_operation, "run_plan_checks", gates)
    monkeypatch.setattr(proof_operation, "issue_proof_attestation", issued)

    _prove(_options(execute=True, full=True), root=tmp_path, json_output=True)

    assert (emitted[-1].required_gaps, emitted[-1].next_action) == ((gap,), next_action)
    issued.assert_not_called()
