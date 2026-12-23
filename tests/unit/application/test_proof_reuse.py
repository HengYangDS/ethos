"""An executed proof reuses its HEAD's admitted proof, on real repositories and real admission."""

from contextlib import contextmanager
from datetime import UTC
from datetime import datetime
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.mutation.lane_retirement.linked_effect as linked_effect
import ethos.application.proof.operation as proof_operation
import ethos.application.proof.reuse as proof_reuse
from ethos.adapters.gates.proof_slot import SlotAdmission
from ethos.adapters.mutation.proof import persist_proof_attestation
from ethos.adapters.mutation.proof import proof_for_repository_transition
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.application.land.closeout import land_next_action
from ethos.application.proof.operation import prove_repository
from ethos.application.proof.start import ProofStart
from ethos.contracts.operations.prove import ProofRequest
from ethos.contracts.plan import compile_plan
from ethos.contracts.semantic import Commitment
from ethos.contracts.semantic import Facts
from tests.support.governed_repository import adopted_repository
from tests.support.governed_repository import commit_fixture
from tests.support.governed_repository import git
from tests.support.governed_repository import write_active_commitment
from tests.support.lane_scenarios import leased_worktree
from tests.support.proof import conformant_proof_checks
from tests.support.proof import current_proof_plan
from tests.support.proof import declare_native_proof_checks
from tests.support.proof import issue_conformant_proof
from tests.support.proof import proof_carrying_plan
from tests.support.semantic import reissue_attestation

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Generator
    from contextlib import AbstractContextManager
    from pathlib import Path

    from ethos.contracts.plan import TransitionPlan
    from ethos.contracts.semantic import Attestation
    from ethos.result import EthosResult


class ReachedGatesError(Exception):
    """The run was not answered by an earlier proof."""


_WHILE_QUEUED = "proof_settled_while_queued"
_MISMATCH = {"severity": "note", "code": "gate_input_mismatch", "message": "an earlier one differs"}
_NOTE: dict[str, object] = {
    "severity": "note",
    "code": "fixture_start_note",
    "message": "seen at the start",
}


def _reached(**_arguments: object) -> None:
    raise ReachedGatesError


def _start_with_a_note(*_arguments: object, **_options: object) -> ProofStart:
    return ProofStart(notes=(_NOTE,))


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A clean governed repository, outside a Work Lane, whose HEAD has no proof."""
    root, _head = adopted_repository(tmp_path)
    declare_native_proof_checks(
        root, test="print('tests green')", typecheck="print('static green')"
    )
    write_active_commitment(root)
    commit_fixture(root, "ci: declare real proof gates")
    return root


def _proof(root: Path, verifier: str = "agent:test:case:first", *, lane: str = "") -> Attestation:
    """Issue a full proof of the current HEAD, bound to a Lease of `lane` when one is named."""
    head = git(root, "rev-parse", "HEAD")
    proof = issue_conformant_proof(
        root, head, full=True, issuer=verifier, issued_at=datetime.now(UTC)
    )
    if not lane:
        return proof
    plan = current_proof_plan(root, expected_head=head, full=True)
    lease = {"lane_ref": lane, "generation": 1, "holder_ref": verifier}
    values = dict(plan.facts.get("values") or {}) | {"lease_generation": lease}
    moved = compile_plan(
        Commitment.model_validate(dict(plan.commitment)),
        Facts.model_validate(plan.facts | {"values": values, "observed_at": datetime.now(UTC)}),
        plan.nodes,
        policy=dict(plan.policy),
        prior_attestations=dict(plan.prior_attestations),
    )
    return proof_carrying_plan(proof, moved)


def _prove(root: Path, *, objective: str = "ethos proof") -> EthosResult:
    return prove_repository(root, ProofRequest(execute=True, full=True, objective=objective))


def _proofs(root: Path) -> list[str]:
    """Return the identities of the proofs recorded for the current HEAD."""
    subject = f"git:commit:{git(root, 'rev-parse', 'HEAD')}"
    _selected, members = read_attestation_set(root)
    return sorted(item.id for item in members if item.subject == subject)


def test_an_admitted_proof_answers_the_run(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The result names the recorded proof and its own objective; no gate runs."""
    proof = _proof(repo)
    persist_proof_attestation(repo, proof)
    monkeypatch.setattr(proof_operation, "run_plan_checks", _reached)
    monkeypatch.setattr(proof_operation, "full_proof_start", _start_with_a_note)

    result = _prove(repo, objective="another objective")

    assert (result.verdict, result.state, result.next_action) == ("pass", "proven", "ethos land")
    assert result.data["reused_attestation"] == result.summary["attestation_id"] == proof.id
    assert result.summary["objective"] == proof.payload.body["claim"]["objective"]
    assert result.data["executed"] is False
    assert [dict(note) for note in result.diagnostics] == [_NOTE]
    assert _proofs(repo) == [proof.id]


@pytest.mark.parametrize("change", ["edited", "staged", "untracked"])
def test_a_dirty_source_is_refused_though_its_head_is_proven(repo: Path, change: str) -> None:
    """A proof of the commit says nothing of a worktree or index that differs from it."""
    persist_proof_attestation(repo, _proof(repo))
    path = repo / ("untracked.md" if change == "untracked" else "README.md")
    path.write_text("# not committed\n", encoding="utf-8")
    if change == "staged":
        git(repo, "add", "README.md")

    result = _prove(repo)

    assert (result.verdict, result.required_gaps) == ("block", ("proof_execution_source_mismatch",))


def test_a_retired_lanes_proof_answers_as_publication_reads_it(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Outside a lane, reuse asks what publication asks, so no second proof can contradict."""
    proof = _proof(repo, lane="work/retired")
    persist_proof_attestation(repo, proof)
    monkeypatch.setattr(proof_operation, "run_plan_checks", _reached)

    assert proof_for_repository_transition(repo, git(repo, "rev-parse", "HEAD")) == (proof, [])
    assert _prove(repo).data["reused_attestation"] == proof.id


def test_a_new_lease_holder_is_not_answered_by_the_earlier_holders_proof(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """In a live lane the holder proves for itself; the lane could not land on another's proof."""
    holder = "agent:test:case:current-holder"
    lane = leased_worktree(repo, tmp_path / "lane", holder_ref=holder)
    monkeypatch.setenv("ETHOS_ACTOR", holder)
    persist_proof_attestation(lane, _proof(lane, "agent:test:case:earlier", lane="work/feature"))
    monkeypatch.setattr(proof_operation, "run_plan_checks", _reached)

    with pytest.raises(ReachedGatesError):
        _prove(lane)


def _retire_superseded(root: Path, authority: dict[str, object]) -> None:
    """Compile the superseded retirement of an obsolete lane under `authority`."""
    linked_effect.linked_retirement_plan(
        root,
        {"branch": "work/obsolete", "head": "a" * 40},
        accepted=("dev", git(root, "rev-parse", "HEAD")),
        authority=authority,
        mode="superseded",
        actor="agent:test:case:retirement",
        worktree_clean=True,
    )


def test_superseded_retirement_accepts_the_proof_that_answers_a_run(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A retired lane's proof of the accepted HEAD, which no run repeats, still carries intent."""
    persist_proof_attestation(repo, _proof(repo, lane="work/retired"))
    head = git(repo, "rev-parse", "HEAD")
    compiled: list[object] = []
    monkeypatch.setattr(
        linked_effect,
        "compile_observed_git_effect",
        lambda _root, commitment, *_a, **_k: compiled.append(commitment),
    )

    _retire_superseded(repo, {"branch": "dev", "head": head})

    assert [getattr(commitment, "id", "") for commitment in compiled] == ["change:fixture-change"]


def test_superseded_retirement_names_why_the_accepted_heads_proofs_are_refused(repo: Path) -> None:
    """A HEAD whose proofs contradict cannot be proven again, so that is not what is asked for."""
    for verifier in ("agent:test:case:first", "agent:test:case:second"):
        persist_proof_attestation(repo, _proof(repo, verifier))

    with pytest.raises(ValueError, match=r"^contradiction$"):
        _retire_superseded(repo, {"branch": "dev", "head": git(repo, "rev-parse", "HEAD")})


def test_superseded_retirement_names_why_a_lanes_proof_is_refused(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Under a successor lane, the earlier Lease holder's proof is named as stale, not missing."""
    holder = "agent:test:case:current-holder"
    lane = leased_worktree(repo, tmp_path / "lane", holder_ref=holder)
    monkeypatch.setenv("ETHOS_ACTOR", holder)
    persist_proof_attestation(lane, _proof(lane, "agent:test:case:earlier", lane="work/feature"))
    head = git(lane, "rev-parse", "HEAD")

    with pytest.raises(ValueError, match=r"^proof_lease_generation_stale$"):
        _retire_superseded(repo, {"branch": "work/feature", "head": head, "path": str(lane)})


def test_a_contradicted_head_names_its_way_out(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Two verifiers' proofs contradict; a third is not recorded, and a remedy is named."""
    for verifier in ("agent:test:case:first", "agent:test:case:second"):
        persist_proof_attestation(repo, _proof(repo, verifier))
    monkeypatch.setattr(proof_operation, "run_plan_checks", _reached)

    result = _prove(repo)

    assert (result.verdict, result.required_gaps) == ("block", ("contradiction",))
    assert "new commit" in result.next_action
    assert result.next_action == land_next_action(
        verdict="block", gaps=("contradiction",), current_head=git(repo, "rev-parse", "HEAD")
    )
    assert len(_proofs(repo)) == 2


@pytest.mark.parametrize(
    "narrower",
    [
        ProofRequest(execute=True, full=True, scope="bogus"),
        ProofRequest(execute=True, gate=("sample-static",)),
    ],
    ids=["unknown-scope", "selected-gate"],
)
@pytest.mark.parametrize("verifiers", [("first",), ("first", "second")])
def test_a_narrower_request_goes_on_to_its_gates(
    repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    narrower: ProofRequest,
    verifiers: tuple[str, ...],
) -> None:
    """Neither the full proof nor full proofs that contradict say anything of a narrower request."""
    for verifier in verifiers:
        persist_proof_attestation(repo, _proof(repo, f"agent:test:case:{verifier}"))
    monkeypatch.setattr(proof_operation, "run_plan_checks", _reached)

    with pytest.raises(ReachedGatesError):
        prove_repository(repo, narrower)


@pytest.mark.parametrize("binding", ["commitment_digest", "policy_digest"])
def test_a_proof_with_another_binding_is_not_reused(
    repo: Path, monkeypatch: pytest.MonkeyPatch, binding: str
) -> None:
    """Admission's answer is reused only when it binds this plan's Commitment and policy."""
    other = reissue_attestation(_proof(repo), **{binding: "c" * 64})
    monkeypatch.setattr(proof_reuse, "proof_attestation", lambda *_a, **_k: (other, []))
    monkeypatch.setattr(proof_operation, "run_plan_checks", _reached)

    with pytest.raises(ReachedGatesError):
        _prove(repo)


@pytest.mark.parametrize("moment", ["queued", "running"])
def test_a_proof_recorded_meanwhile_ends_the_run_without_a_second(
    repo: Path, monkeypatch: pytest.MonkeyPatch, moment: str
) -> None:
    """A run that waited for the slot, or whose gates ran, asks again before it records."""
    earlier = _proof(repo)

    @contextmanager
    def slot(*_arguments: object, **_options: object) -> Generator[SlotAdmission]:
        if moment == "queued":
            persist_proof_attestation(repo, earlier)
        yield SlotAdmission(waited_seconds=0.0, load=None, limit=None)

    def gates(
        *,
        plan: TransitionPlan,
        admission: Callable[[], AbstractContextManager[None]],
        **_arguments: object,
    ) -> tuple[list[dict[str, object]], bool]:
        with admission():
            assert moment == "running", "a proof recorded while queued must end the run"
        persist_proof_attestation(repo, earlier)
        return [dict(check) for check in conformant_proof_checks(plan)], True

    monkeypatch.setattr(proof_operation, "full_proof_start", _start_with_a_note)
    monkeypatch.setattr(proof_operation, "admitted_full_proof", slot)
    monkeypatch.setattr(proof_operation, "run_plan_checks", gates)
    compared = SimpleNamespace(data={"gate_inputs": {"record": "r.json"}}, notes=(_MISMATCH,))
    monkeypatch.setattr(proof_operation, "gate_inputs", lambda *_a, **_k: compared)

    result = _prove(repo)

    assert (result.verdict, result.data["reused_attestation"]) == ("pass", earlier.id)
    ran = moment == "running"
    codes = [note["code"] for note in result.diagnostics]
    assert codes == (
        ["gate_input_mismatch", "fixture_start_note"]
        if ran
        else ["fixture_start_note", _WHILE_QUEUED]
    )
    assert result.data["executed"] is ran
    assert ("gate_inputs" in result.data) is ran
    assert result.summary["gate_count"] == len(result.data["checks"])
    assert bool(result.data["checks"]) is ran
    assert _proofs(repo) == [earlier.id]
