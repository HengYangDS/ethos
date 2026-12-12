"""Before its first gate, a full proof reads what would refuse or void it and what saves a proof."""

import subprocess
from contextlib import contextmanager
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

import ethos.application.proof.operation as proof_operation
import ethos.application.proof.start as proof_start
from ethos.adapters.admission.current.authority import CurrentAuthority
from ethos.adapters.admission.current.resolution import CurrentResolution
from ethos.adapters.admission.current.resolution import CurrentScope
from ethos.adapters.gates.proof_slot import SlotAdmission
from ethos.adapters.mutation.remediation.guidance import archive_recovery_command
from ethos.application.proof.operation import prove_repository
from ethos.application.proof.start import ProofStart
from ethos.application.proof.start import full_proof_start
from ethos.application.proof.start import lease_note
from ethos.contracts.gates import Gate
from ethos.contracts.operations.prove import ProofRequest
from ethos.contracts.plan import PlanNode
from ethos.contracts.plan import compile_plan
from ethos.contracts.semantic import Facts
from tests.support.proof import conformant_proof_checks
from tests.support.semantic import attestation_fixture
from tests.support.semantic import commitment_fixture

if TYPE_CHECKING:
    from collections.abc import Callable
    from contextlib import AbstractContextManager
    from pathlib import Path

_NOW = datetime(2026, 12, 13, 1, 0, tzinfo=UTC)
_HORIZON = 10_800.0
_HEAD = "a" * 40
_RESIDUE = Gate(
    id="generated-artifacts",
    kind="check",
    providers=("ethos.adapters.gates.generated_artifacts:generated_artifact_gate_report",),
)
_SLOW = Gate(id="tests", kind="test", command=("tests",), timeout_seconds=7_200)


def _lease(seconds: float, state: str = "valid") -> dict[str, object]:
    return {"lease_state": state, "expires_at": (_NOW + timedelta(seconds=seconds)).isoformat()}


@pytest.mark.parametrize(
    ("lease", "required", "noted"),
    [
        (_lease(_HORIZON - 1), True, True),
        (_lease(_HORIZON + 60), True, False),
        (_lease(-60, "expired"), True, False),
        (_lease(_HORIZON - 1), False, False),
        ({}, True, False),
    ],
    ids=["ends-inside", "ends-after", "expired", "not-required", "no-lease"],
)
def test_a_valid_lease_that_ends_inside_the_horizon_is_noted(
    lease: dict[str, object], *, required: bool, noted: bool
) -> None:
    """Only a valid Lease of a work lane that ends before the horizon gets a note."""
    note = lease_note(lease, required=required, horizon=_HORIZON, now=_NOW)
    assert (note is not None) is noted
    if note is not None:
        assert note["severity"] == "note"
        assert str(lease["expires_at"]) in str(note["message"])


def _plan(*gates: Gate):
    gates = gates or (_SLOW,)
    commitment = commitment_fixture(id="change:fixture", acceptance=("acceptance:fixture",))
    return compile_plan(
        commitment,
        Facts(repository=commitment.id, head=_HEAD, tree="b" * 40, observed_at=_NOW, values={}),
        tuple(PlanNode(id=gate.id, kind="check", command=("gate",)) for gate in gates),
        policy={
            "gates": [
                {
                    "id": gate.id,
                    "kind": gate.kind,
                    "command": ["gate"],
                    "trust_bearing": True,
                    "evidence_class": "test",
                }
                for gate in gates
            ]
        },
    )


def _resolution(*, lease: dict[str, object], remaining: int | None = None) -> CurrentResolution:
    authority = CurrentAuthority(
        verdict="pass",
        reason="",
        branch="work/fixture",
        actor="agent:test",
        lease=lease,
        current_head=_HEAD,
        current_tree="b" * 40,
    )
    rows = [] if remaining is None else [{"name": "fixture", "progress": {"remaining": remaining}}]
    return CurrentResolution(
        verdict="pass",
        authority=authority,
        commitment=None,
        scope=CurrentScope(()),
        openspec={"lifecycle": {"changes": rows}},
    )


def _repository(tmp_path: Path, *, residue: bool) -> Path:
    root = tmp_path / "repo"
    subprocess.run(("git", "init", "-q", str(root)), check=True)
    if residue:
        (root / ".pytest_cache").mkdir()
        (root / ".pytest_cache" / "README.md").write_text("cache\n", encoding="utf-8")
    return root


def _gates(monkeypatch: pytest.MonkeyPatch, *gates: Gate) -> None:
    monkeypatch.setattr(proof_start, "planned_gates", lambda _root, _plan: gates)


def test_residue_refuses_with_the_policys_own_gaps(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A planned gate that reads the residue policy makes its refusal the proof's."""
    root = _repository(tmp_path, residue=True)
    _gates(monkeypatch, _RESIDUE, _SLOW)
    start = full_proof_start(root, _resolution(lease=_lease(86_400)), _plan(_RESIDUE), now=_NOW)
    assert start.gaps == (
        "generated_artifact_root_cache_drift:.pytest_cache",
        "generated_artifact_root_cache_drift:.pytest_cache/README.md",
    )


def test_a_clean_root_or_no_residue_gate_adds_no_gap(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A clean root passes; without a residue gate the policy is never applied."""
    clean = _repository(tmp_path, residue=False)
    _gates(monkeypatch, _RESIDUE)
    assert full_proof_start(clean, _resolution(lease=_lease(86_400)), _plan(), now=_NOW).gaps == ()

    def unexpected(_root: Path) -> dict[str, object]:
        pytest.fail("no planned gate reads the residue policy")

    monkeypatch.setattr(proof_start, "generated_artifact_gate_report", unexpected)
    _gates(monkeypatch, _SLOW)
    resolution = _resolution(lease=_lease(86_400))
    assert full_proof_start(clean, resolution, _plan(), now=_NOW).gaps == ()


def test_the_horizon_is_the_admission_bound_and_the_slowest_gate(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A Lease that outlasts the admission bound alone but not the slowest gate is noted."""
    root = _repository(tmp_path, residue=False)
    _gates(monkeypatch, _SLOW)
    monkeypatch.setattr(proof_start, "seconds", lambda _kind: 3_600.0)
    inside = full_proof_start(root, _resolution(lease=_lease(10_000)), _plan(), now=_NOW)
    after = full_proof_start(root, _resolution(lease=_lease(11_000)), _plan(), now=_NOW)
    assert [note["code"] for note in inside.notes] == ["work_lane_lease_ends_inside_proof"]
    assert inside.next_action == f"ethos lane lease renew --root {root} --json"
    assert after.notes == ()
    assert after.next_action == ""


@pytest.mark.parametrize(("remaining", "noted"), [(0, True), (1, False), (None, False)])
def test_a_complete_change_names_its_archive(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, remaining: int | None, *, noted: bool
) -> None:
    """The one Change row with no remaining task is named with the archive verb's command."""
    root = _repository(tmp_path, residue=False)
    _gates(monkeypatch, _SLOW)
    resolution = _resolution(lease=_lease(86_400), remaining=remaining)
    start = full_proof_start(root, resolution, _plan(), now=_NOW)
    assert start.gaps == ()
    if noted:
        assert [note["code"] for note in start.notes] == ["openspec_change_complete_unarchived"]
        assert start.next_action == archive_recovery_command("fixture", _HEAD)
    else:
        assert (start.notes, start.next_action) == ((), "")


def test_the_lease_renewal_comes_before_the_archive(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The archive verb needs a live Lease too, so the renewal is named first."""
    root = _repository(tmp_path, residue=False)
    _gates(monkeypatch, _SLOW)
    resolution = _resolution(lease=_lease(60), remaining=0)
    start = full_proof_start(root, resolution, _plan(), now=_NOW)
    assert [note["code"] for note in start.notes] == [
        "work_lane_lease_ends_inside_proof",
        "openspec_change_complete_unarchived",
    ]
    assert start.next_action.startswith("ethos lane lease renew")


def _operation(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, start: ProofStart) -> Path:
    """Arrange one governed proof whose start is `start`; return its root."""
    repo = tmp_path / "operation"
    repo.mkdir(parents=True)
    plan = _plan()
    audit = {
        "verdict": "pass",
        "mode": "repository",
        "governance_context": {"contract": "governed_repository"},
        "required_gaps": [],
        "openspec": {"mode": "shape"},
    }
    lifecycle = {"verdict": "pass", "change": "", "required_gaps": [], "summary": {}}
    resolution = CurrentResolution(
        verdict="pass",
        authority=None,
        commitment=commitment_fixture(id="change:fixture", acceptance=("acceptance:fixture",)),
        scope=CurrentScope(("changed.py",)),
    )
    record = attestation_fixture(
        predicate="proof:repository",
        verifier="agent:test:proof-start",
        subject="repository:proof-start",
        issued_at=_NOW,
        verdict="pass",
        payload_kind="proof:repository",
        payload_body={"artifact": {"path": "artifact.json", "sha256": "sha256:" + "d" * 64}},
        commitment_digest="a" * 64,
    )

    @contextmanager
    def admitted(_root: Path, **_kwargs: object):
        yield SlotAdmission(waited_seconds=0.0, load=1.0, limit=9.0)

    def gates(*, admission: Callable[[], AbstractContextManager[None]] | None, **_kwargs: object):
        if admission is not None:
            with admission():
                pass
        return list(conformant_proof_checks(plan)), True

    monkeypatch.setattr(proof_operation, "_proof_preflight", lambda **_kwargs: None)
    monkeypatch.setattr(
        proof_operation, "_proof_context", lambda *_a, **_k: (_HEAD, audit, resolution, lifecycle)
    )
    monkeypatch.setattr(proof_operation, "proof_plan", lambda *_args, **_kwargs: plan)
    monkeypatch.setattr(proof_operation, "full_proof_start", lambda *_args, **_kwargs: start)
    monkeypatch.setattr(proof_operation, "run_plan_checks", gates)
    monkeypatch.setattr(proof_operation, "admitted_full_proof", admitted)
    monkeypatch.setattr(proof_operation, "issue_proof_attestation", lambda *_a, **_k: record)
    monkeypatch.setattr(proof_operation, "persist_proof_attestation", lambda *_a, **_k: None)
    return repo


def test_a_refused_start_runs_no_gate_and_asks_no_admission(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Residue that the gates would refuse ends the proof before its first gate."""
    gaps = ("generated_artifact_root_cache_drift:.pytest_cache",)
    repo = _operation(monkeypatch, tmp_path, ProofStart(gaps=gaps))

    def unexpected(*_args: object, **_kwargs: object) -> None:
        pytest.fail("a refused start runs no gate and asks for no admission")

    monkeypatch.setattr(proof_operation, "run_plan_checks", unexpected)
    monkeypatch.setattr(proof_operation, "admitted_full_proof", unexpected)
    result = prove_repository(repo, ProofRequest(execute=True, full=True))
    assert (result.verdict, result.state, result.required_gaps) == ("block", "gapped", gaps)


@pytest.mark.parametrize("execute", [False, True], ids=["preview", "executed"])
def test_a_start_note_keeps_the_decision(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, *, execute: bool
) -> None:
    """A note changes no verdict, state or gap; only a preview takes its next action."""
    note: dict[str, object] = {
        "severity": "note",
        "code": "openspec_change_complete_unarchived",
        "message": "complete",
    }
    archive = archive_recovery_command("fixture", _HEAD)
    request = ProofRequest(execute=execute, full=True)
    plain = prove_repository(_operation(monkeypatch, tmp_path / "plain", ProofStart()), request)
    started = ProofStart(notes=(note,), next_action=archive)
    noted = prove_repository(_operation(monkeypatch, tmp_path / "noted", started), request)

    fields = ("verdict", "state", "required_gaps")
    assert [getattr(noted, name) for name in fields] == [getattr(plain, name) for name in fields]
    assert note in noted.diagnostics
    assert noted.next_action == (plain.next_action if execute else archive)
    assert plain.next_action != archive
