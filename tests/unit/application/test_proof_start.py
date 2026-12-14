"""Before its first gate, a full proof reads what would refuse or void it and what saves a proof."""

import subprocess
import tomllib
from contextlib import contextmanager
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

import ethos.application.proof.operation as proof_operation
import ethos.application.proof.start as proof_start
from ethos.adapters.admission.current.authority import CurrentAuthority
from ethos.adapters.admission.current.resolution import CurrentResolution
from ethos.adapters.admission.current.resolution import CurrentScope
from ethos.adapters.gates.proof_slot import SlotAdmission
from ethos.adapters.mutation.remediation.guidance import archive_change_command
from ethos.adapters.mutation.remediation.guidance import lease_command
from ethos.application.proof.operation import prove_repository
from ethos.application.proof.start import ProofStart
from ethos.application.proof.start import full_proof_start
from ethos.application.proof.start import lease_note
from ethos.contracts.gates import Gate
from ethos.contracts.operations.prove import ProofRequest
from ethos.contracts.plan import PlanNode
from ethos.contracts.plan import compile_plan
from ethos.contracts.semantic import Facts
from ethos.repository.policy.gates import gate_execution_identity
from tests.support.proof import conformant_proof_checks
from tests.support.semantic import attestation_fixture
from tests.support.semantic import commitment_fixture

if TYPE_CHECKING:
    from collections.abc import Callable
    from contextlib import AbstractContextManager

_ROOT = Path(__file__).resolve().parents[3]
_NOW = datetime(2026, 12, 13, 1, 0, tzinfo=UTC)
_HORIZON = 10_800.0
_HEAD = "a" * 40
_DRIFT = (
    "generated_artifact_root_cache_drift:.pytest_cache",
    "generated_artifact_root_cache_drift:.pytest_cache/README.md",
)
_RESIDUE = Gate(
    id="generated-artifacts",
    kind="check",
    providers=("ethos.adapters.gates.generated_artifacts:generated_artifact_gate_report",),
)
_SLOW = Gate(id="tests", kind="test", command=("tests",), timeout_seconds=7_200)


def _lease(seconds: float, state: str = "valid") -> dict[str, object]:
    return {"lease_state": state, "expires_at": (_NOW + timedelta(seconds=seconds)).isoformat()}


_LONG = _lease(86_400)


@pytest.mark.parametrize(
    ("lease", "required", "noted"),
    [
        (_lease(_HORIZON - 1), True, True),
        (_lease(_HORIZON + 60), True, False),
        (_lease(-60, "expired"), True, False),
        (_lease(_HORIZON - 1), False, False),
        ({}, True, False),
        ({"lease_state": "valid", "expires_at": "2026-12-13T01:00:00"}, True, False),
    ],
    ids=["ends-inside", "ends-after", "expired", "not-required", "no-lease", "naive"],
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
        tuple(
            PlanNode(id=gate.id, kind="check", command=gate_execution_identity(gate))
            for gate in gates
        ),
        policy={
            "gates": [
                {
                    "id": gate.id,
                    "kind": gate.kind,
                    "command": list(gate_execution_identity(gate)),
                    "trust_bearing": True,
                    "evidence_class": "test",
                    **({"timeout_seconds": gate.timeout_seconds} if gate.timeout_seconds else {}),
                }
                for gate in gates
            ]
        },
    )


def _resolution(
    *, lease: dict[str, object], remaining: int | None = None, total: int = 3
) -> CurrentResolution:
    authority = CurrentAuthority(
        verdict="pass",
        reason="",
        branch="work/fixture",
        actor="agent:test",
        lease=lease,
        current_head=_HEAD,
        current_tree="b" * 40,
    )
    progress = {"total": total, "remaining": remaining}
    rows = [] if remaining is None else [{"name": "fixture", "progress": progress}]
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


def test_the_registrys_own_spelling_reaches_the_residue_policy(tmp_path: Path) -> None:
    """Every gate of ETHOS's registry, planned as the compiler plans it, reads residue."""
    registry = tomllib.loads((_ROOT / "system/repository-gates.toml").read_text(encoding="utf-8"))
    plan = _plan(*(Gate.model_validate(row) for row in registry["gates"]))
    residue = _repository(tmp_path / "residue", residue=True)
    clean = _repository(tmp_path / "clean", residue=False)
    resolution = _resolution(lease=_LONG)

    assert full_proof_start(residue, resolution, plan, execute=True, now=_NOW).gaps == _DRIFT
    assert full_proof_start(clean, resolution, plan, execute=True, now=_NOW) == ProofStart()


def test_a_preview_notes_residue_and_names_its_removal(tmp_path: Path) -> None:
    """A preview adds no gap, so a caller that reads its gaps is not refused by residue."""
    root = _repository(tmp_path, residue=True)
    start = full_proof_start(
        root, _resolution(lease=_LONG), _plan(_RESIDUE), execute=False, now=_NOW
    )
    (note,) = start.notes
    assert start.gaps == ()
    assert note["code"] == "generated_artifact_residue_before_proof"
    assert all(gap in str(note["message"]) for gap in _DRIFT)
    assert start.next_action.startswith("remove the generated residue")


def test_without_a_residue_gate_the_policy_is_not_applied(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A plan whose gates do not run the residue provider never reads the root for it."""

    def unexpected(_root: Path) -> dict[str, object]:
        pytest.fail("no planned gate runs the residue provider")

    monkeypatch.setattr(proof_start, "generated_artifact_gate_report", unexpected)
    root = _repository(tmp_path, residue=True)
    start = full_proof_start(root, _resolution(lease=_LONG), _plan(), execute=True, now=_NOW)
    assert start == ProofStart()


def test_a_refusal_names_the_residue_removal() -> None:
    """The refusal carries the residue gaps and the step that clears them."""
    refusal = ProofStart(gaps=_DRIFT).refusal()
    assert refusal is not None
    assert (refusal.verdict, refusal.state, refusal.required_gaps) == ("block", "gapped", _DRIFT)
    assert refusal.next_action.startswith("remove the generated residue")
    assert ProofStart().refusal() is None


def test_the_horizon_is_the_admission_bound_and_the_slowest_gate(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A Lease that outlasts the admission bound alone but not the slowest gate is noted."""
    root = _repository(tmp_path, residue=False)
    monkeypatch.setattr(proof_start, "seconds", lambda _kind: 3_600.0)
    plan = _plan(_SLOW, _RESIDUE)
    inside = full_proof_start(
        root, _resolution(lease=_lease(10_000)), plan, execute=False, now=_NOW
    )
    after = full_proof_start(root, _resolution(lease=_lease(11_000)), plan, execute=False, now=_NOW)
    assert [note["code"] for note in inside.notes] == ["work_lane_lease_ends_inside_proof"]
    assert inside.next_action == lease_command("renew", root)
    assert after == ProofStart()


@pytest.mark.parametrize(
    ("remaining", "total", "noted"),
    [(0, 3, True), (1, 3, False), (0, 0, False), (None, 3, False)],
    ids=["complete", "remaining-task", "no-tasks", "no-change"],
)
def test_a_complete_change_names_its_archive(
    tmp_path: Path, remaining: int | None, total: int, *, noted: bool
) -> None:
    """The one Change row with tasks and none remaining is named with the archive preview."""
    root = _repository(tmp_path, residue=False)
    resolution = _resolution(lease=_LONG, remaining=remaining, total=total)
    start = full_proof_start(root, resolution, _plan(), execute=False, now=_NOW)
    assert start.gaps == ()
    if noted:
        assert [note["code"] for note in start.notes] == ["openspec_change_complete_unarchived"]
        assert start.next_action == archive_change_command("fixture", _HEAD)
    else:
        assert start == ProofStart()


def test_residue_then_the_lease_then_the_archive(tmp_path: Path) -> None:
    """The step that would refuse the proof comes first; the archive needs a live Lease too."""
    root = _repository(tmp_path, residue=True)
    resolution = _resolution(lease=_lease(60), remaining=0)
    plan = _plan(_RESIDUE)
    start = full_proof_start(root, resolution, plan, execute=False, now=_NOW)
    assert [note["code"] for note in start.notes] == [
        "generated_artifact_residue_before_proof",
        "work_lane_lease_ends_inside_proof",
        "openspec_change_complete_unarchived",
    ]
    assert start.next_action.startswith("remove the generated residue")
    clean = _repository(tmp_path / "clean", residue=False)
    renewal = full_proof_start(clean, resolution, plan, execute=False, now=_NOW)
    assert renewal.next_action == lease_command("renew", clean)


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


def test_a_refused_start_runs_no_gate(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Residue that the gates would refuse ends an executed proof before its first gate."""
    repo = _operation(monkeypatch, tmp_path, ProofStart(gaps=_DRIFT))

    def unexpected(*_args: object, **_kwargs: object) -> None:
        pytest.fail("a refused start runs no gate and asks for no admission")

    monkeypatch.setattr(proof_operation, "run_plan_checks", unexpected)
    monkeypatch.setattr(proof_operation, "admitted_full_proof", unexpected)
    result = prove_repository(repo, ProofRequest(execute=True, full=True))
    assert (result.verdict, result.state, result.required_gaps) == ("block", "gapped", _DRIFT)


def test_a_proof_that_is_not_full_reads_no_start(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Only a full proof reads its start; a default or focused one is unchanged."""
    repo = _operation(monkeypatch, tmp_path, ProofStart())

    def unexpected(*_args: object, **_kwargs: object) -> ProofStart:
        pytest.fail("a proof without --full reads no start")

    monkeypatch.setattr(proof_operation, "full_proof_start", unexpected)
    result = prove_repository(repo, ProofRequest())
    assert (result.verdict, result.state) == ("pass", "ready")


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
    archive = archive_change_command("fixture", _HEAD)
    request = ProofRequest(execute=execute, full=True)
    plain = prove_repository(_operation(monkeypatch, tmp_path / "plain", ProofStart()), request)
    started = ProofStart(notes=(note,), next_action=archive)
    noted = prove_repository(_operation(monkeypatch, tmp_path / "noted", started), request)

    fields = ("verdict", "state", "required_gaps")
    assert [getattr(noted, name) for name in fields] == [getattr(plain, name) for name in fields]
    assert note in noted.diagnostics
    assert noted.next_action == (plain.next_action if execute else archive)
    assert plain.next_action != archive
