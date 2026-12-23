"""Proof is an application operation: it returns the result that `ethos prove` renders."""

import json
from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING

import pytest

import ethos.application.proof.operation as proof_operation
from ethos.adapters.admission.current.resolution import CurrentResolution
from ethos.adapters.admission.current.resolution import CurrentScope
from ethos.application.proof.operation import prove_repository
from ethos.contracts.operations.prove import ProofRequest
from ethos.contracts.plan import PlanNode
from ethos.contracts.plan import compile_plan
from ethos.contracts.semantic import Facts
from tests.support.ethos_cli_runner import run_ethos_raw
from tests.support.governed_repository import init_git_repo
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
        verdict="pass", authority=None, commitment=commitment, scope=CurrentScope(("changed.py",))
    )
    audit = {"verdict": "pass", "mode": "repository", "required_gaps": [], "openspec": {}}
    monkeypatch.setattr(
        proof_operation, "workspace_status_observation", lambda *_a, **_k: ("status", None)
    )
    monkeypatch.setattr(proof_operation, "resolve_current_resolution", lambda *_a, **_k: binding)
    monkeypatch.setattr(proof_operation.status_domain, "audit_for_root", lambda *_a, **_k: audit)
    monkeypatch.setattr(proof_operation, "proof_plan", lambda *_args, **_kwargs: plan)
    result = prove_repository(tmp_path, ProofRequest())
    assert (result.required_gaps, result.data) == (("plan_not_admitted",), {})
    # An executing proof refused before its gates names them, by its plan and by its repository.
    executing = ProofRequest(execute=True, gate=("gate",))
    unrun = {"executed": False, "not_run": ("gate",)}
    refused = prove_repository(tmp_path, executing)
    assert (refused.required_gaps, refused.data) == (("plan_not_admitted",), unrun)
    audit.update(verdict="block", required_gaps=["repository_gap"])
    refused = prove_repository(tmp_path, executing)
    assert (refused.required_gaps, refused.data) == (("repository_gap",), unrun)
