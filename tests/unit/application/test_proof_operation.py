"""Proof is an application operation: it returns the result that `ethos prove` renders."""

import json
from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING

import pytest

import ethos.application.proof.operation as proof_operation
import ethos.application.proof.reuse as proof_reuse
from ethos.adapters.admission.current.resolution import CurrentResolution
from ethos.adapters.admission.current.resolution import CurrentScope
from ethos.application.proof.operation import prove_repository
from ethos.application.proof.start import ProofStart
from ethos.contracts.operations.prove import ProofRequest
from ethos.contracts.plan import PlanNode
from ethos.contracts.plan import compile_plan
from ethos.contracts.semantic import Facts
from tests.support.ethos_cli_runner import run_ethos_raw
from tests.support.governed_repository import init_git_repo
from tests.support.semantic import attestation_fixture
from tests.support.semantic import commitment_fixture

if TYPE_CHECKING:
    from pathlib import Path

_FIELDS = ("verdict", "state", "required_gaps", "next_action")


@pytest.mark.parametrize(
    ("proof_request", "argv"),
    [
        (
            ProofRequest(acceptance_purpose="local-source", gate=("ruff",)),
            ("--acceptance-purpose", "local-source", "--gate", "ruff"),
        ),
        (
            {"acceptance_purpose": "local-source", "gate": ["ruff"]},
            ("--acceptance-purpose", "local-source", "--gate", "ruff"),
        ),
        (ProofRequest(), ()),
    ],
    ids=["refused-mode", "refused-mode-mapping", "unadopted-repository"],
)
def test_the_operation_returns_what_the_command_renders(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    proof_request: ProofRequest | dict[str, object],
    argv: tuple[str, ...],
) -> None:
    """In process, proof writes no stdout, raises no exit and agrees with the rendered result."""
    repo = init_git_repo(tmp_path / "repo")

    returned = prove_repository(repo, proof_request).to_dict()
    written = capsys.readouterr().out
    rendered = json.loads(run_ethos_raw("prove", *argv, "--root", str(repo), "--json").stdout)

    assert written == ""
    assert returned["verdict"] != "pass"
    assert {name: returned[name] for name in _FIELDS} == {name: rendered[name] for name in _FIELDS}


def test_a_plan_that_blocks_without_naming_a_gap_is_refused_by_name(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A non-passing plan always carries a gap; an empty set is itself the refusal.

    The repository is observed by the three functions `_proof_context` calls, not by faking
    `_proof_context` itself: a fake of the private helper is coupled to its name and to the order
    and arity of the tuple it returns, so a rename or a reordering keeps this case green while the
    real unpack breaks, and a wrong element order is accepted. The plan is whatever `proof_plan`
    returns, and this one is the state the contract forbids: a plan that blocks and names no gap.
    It is built by `model_copy(update=...)`, which skips validation on purpose, so the fallback
    that names `plan_not_admitted` is exercised against a plan no `compile_plan` would produce —
    the fallback is a defensive default, and this is the one case that can reach it.
    """
    commitment = commitment_fixture(id="change:proof-command", acceptance=("acceptance:fixture",))
    plan = compile_plan(
        commitment,
        Facts(
            repository=commitment.id,
            head="a" * 40,
            tree="b" * 40,
            observed_at=datetime.now(UTC),
            values={},
        ),
        (PlanNode(id="gate", kind="check", command=("gate",)),),
        policy={"gates": []},
    ).model_copy(update={"verdict": "block", "required_gaps": ()})
    binding = CurrentResolution(
        verdict="pass",
        authority=None,
        commitment=commitment,
        scope=CurrentScope(("changed.py",)),
    )
    audit = {
        "verdict": "pass",
        "mode": "repository",
        "required_gaps": [],
        "openspec": {},
    }
    monkeypatch.setattr(
        proof_operation,
        "workspace_status_observation",
        lambda *_a, **_k: ("status", None),
    )
    monkeypatch.setattr(proof_operation, "resolve_current_resolution", lambda *_a, **_k: binding)
    monkeypatch.setattr(proof_operation.status_domain, "audit_for_root", lambda *_a, **_k: audit)
    monkeypatch.setattr(proof_operation, "proof_plan", lambda *_args, **_kwargs: plan)
    result = prove_repository(tmp_path, ProofRequest())
    assert result.required_gaps == ("plan_not_admitted",)


def _reuse_operation(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, *, gaps: list[str] | None = None
) -> tuple[Path, object, object]:
    """Arrange an executed proof whose admission answers with one record or `gaps`."""
    repo = init_git_repo(tmp_path / "reuse")
    head = "a" * 40
    commitment = commitment_fixture(id="change:proof-reuse", acceptance=("acceptance:fixture",))
    plan = compile_plan(
        commitment,
        Facts(
            repository=commitment.id,
            head=head,
            tree="b" * 40,
            observed_at=datetime.now(UTC),
            values={},
        ),
        (PlanNode(id="gate", kind="check", command=("gate",)),),
        policy={"gates": []},
    )
    resolution = CurrentResolution(
        verdict="pass",
        authority=None,
        commitment=commitment,
        scope=CurrentScope(("changed.py",)),
    )
    audit = {
        "verdict": "pass",
        "mode": "repository",
        "governance_context": {"contract": "governed_repository"},
        "required_gaps": [],
        "openspec": {"mode": "shape"},
    }
    lifecycle = {"verdict": "pass", "change": "", "required_gaps": [], "summary": {}}
    record = attestation_fixture(
        predicate="proof:execution",
        verifier="agent:test:case:proof",
        subject=f"git:commit:{head}",
        issued_at=datetime.now(UTC),
        payload_kind="proof:execution",
        payload_body={"artifact": {"path": "artifact.json", "sha256": "sha256:" + "d" * 64}},
        commitment_digest=plan.inputs.commitment,
        policy_digest=plan.inputs.policy,
    )
    answer = (None, list(gaps)) if gaps is not None else (record, [])
    monkeypatch.setattr(proof_operation, "_proof_preflight", lambda **_kwargs: None)
    monkeypatch.setattr(
        proof_operation,
        "_proof_context",
        lambda *_a, **_k: (head, audit, resolution, lifecycle),
    )
    monkeypatch.setattr(proof_operation, "proof_plan", lambda *_a, **_k: plan)
    monkeypatch.setattr(proof_operation, "full_proof_start", lambda *_a, **_k: ProofStart())
    monkeypatch.setattr(proof_reuse, "proof_attestation", lambda *_a, **_k: answer)
    return repo, plan, record


def test_an_executed_proof_reuses_the_admitted_proof_of_its_head(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """An admitted proof of the same Commitment and policy answers an executed run."""
    repo, _plan, record = _reuse_operation(monkeypatch, tmp_path)

    def unexpected(*_args: object, **_kwargs: object) -> None:
        pytest.fail("an admitted proof runs no gate and records no proof")

    for name in (
        "run_plan_checks",
        "admitted_full_proof",
        "issue_proof_attestation",
        "persist_proof_attestation",
    ):
        monkeypatch.setattr(proof_operation, name, unexpected)
    result = prove_repository(repo, ProofRequest(execute=True, full=True))
    assert (result.verdict, result.state) == ("pass", "proven")
    assert result.summary["attestation_id"] == record.id
    assert result.next_action == "ethos land"


def test_a_contradicted_head_stops_another_executed_proof(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A HEAD whose current proofs contradict records no third proof."""
    repo, _plan, _record = _reuse_operation(monkeypatch, tmp_path, gaps=["contradiction"])

    def unexpected(*_args: object, **_kwargs: object) -> None:
        pytest.fail("a contradicted HEAD runs no gate and records no proof")

    for name in (
        "run_plan_checks",
        "admitted_full_proof",
        "issue_proof_attestation",
        "persist_proof_attestation",
    ):
        monkeypatch.setattr(proof_operation, name, unexpected)
    result = prove_repository(repo, ProofRequest(execute=True, full=True))
    assert (result.verdict, result.state) == ("block", "gapped")
    assert result.required_gaps == ("contradiction",)


def test_a_proof_of_another_commitment_is_not_reused(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Another Commitment's admitted proof does not answer this plan."""
    repo, _plan, record = _reuse_operation(monkeypatch, tmp_path)
    other = record.model_copy(update={"commitment_digest": "c" * 64})
    monkeypatch.setattr(proof_reuse, "proof_attestation", lambda *_a, **_k: (other, []))

    class ReachedGatesError(Exception):
        pass

    def reached(*_args: object, **_kwargs: object) -> object:
        raise ReachedGatesError

    monkeypatch.setattr(proof_operation, "run_plan_checks", reached)
    with pytest.raises(ReachedGatesError):
        prove_repository(repo, ProofRequest(execute=True, full=True))
