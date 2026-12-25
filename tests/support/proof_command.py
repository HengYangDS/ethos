"""Arrange a proof command over a fixture plan and capture what it emits."""

from datetime import UTC
from datetime import datetime
from functools import partial
from typing import TYPE_CHECKING

import ethos.application.proof.operation as proof_operation
import ethos.surface.cli.catalog as proof_cli
from ethos.adapters.admission.current.resolution import CurrentResolution
from ethos.adapters.admission.current.resolution import CurrentScope
from ethos.application.proof.start import ProofStart
from ethos.contracts.operations.prove import ProofRequest
from ethos.contracts.plan import PlanNode
from ethos.contracts.plan import compile_plan
from ethos.contracts.semantic import Facts
from tests.support.proof import conformant_proof_checks
from tests.support.semantic import commitment_fixture

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

run_prove = partial(proof_cli.run, "prove")


def proof_plan(*, gap: str = "", gaps: tuple[str, ...] = ()):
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


def proof_check(*, verdict: str = "pass", trust_bearing: bool = True) -> dict[str, object]:
    return conformant_proof_checks(proof_plan())[0] | {
        "exit_code": 0 if verdict != "unknown" else None,
        "verdict": verdict,
        "trust_bearing": trust_bearing,
    }


def proof_options(**updates: object) -> ProofRequest:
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


def arrange_proof_command(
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
    selected_plan = plan or proof_plan()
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
        proof_operation,
        "run_plan_checks",
        lambda **_kwargs: (list(checks or (proof_check(),)), runs_ok),
    )
    monkeypatch.setattr(proof_operation, "full_proof_start", lambda *_args, **_kwargs: ProofStart())
    monkeypatch.setattr(proof_cli, "emit", lambda result, **_kwargs: emitted.append(result))
    return repo, emitted
