"""Proof consumption binds exact live intent, evidence applicability and effect authority."""

import hashlib
import json
import subprocess
from dataclasses import replace
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from functools import partial
from types import SimpleNamespace
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

import ethos.adapters.mutation.proof as proof_module
import ethos.adapters.mutation.proof_admission as proof_admission
import ethos.adapters.openspec.lifecycle.archive_transition as archive
import ethos.adapters.repo.gate_policy as gate_policy
from ethos.adapters.mutation.proof import persist_proof_attestation
from ethos.adapters.mutation.proof import proof_gaps
from ethos.adapters.mutation.proof_artifacts import cite_plan
from ethos.adapters.mutation.remediation.guidance import remediation_for_gaps
from ethos.adapters.openspec.commitment import load_openspec_commitment
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.plan import compile_plan
from ethos.contracts.semantic import Attestation
from ethos.contracts.semantic import Commitment
from ethos.contracts.semantic import Facts
from ethos.contracts.value import frozen_tuple
from ethos.contracts.value import mutable_json
from ethos.repository.paradigm.parameters import seconds
from tests.support.ethos_cli_runner import run_ethos
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import prepared_work_lane
from tests.support.literal_cases import literal_case
from tests.support.proof import assert_selected_proof
from tests.support.proof import current_proof_plan
from tests.support.proof import issue_conformant_proof
from tests.support.proof import proof_carrying_plan
from tests.support.proof import proof_repository
from tests.support.proof import store_proof
from tests.support.semantic import commitment_fixture
from tests.support.semantic import reissue_attestation

if TYPE_CHECKING:
    from pathlib import Path

    from tests.support.governed_repository import WorkLaneFixture


_issue = partial(issue_conformant_proof, issuer="agent:test:case:proof")


@pytest.mark.parametrize(
    "case",
    [
        "malformed_json",
        "wrong_head",
        "invalid_gaps",
        "registry_invalid",
        "missing_plan",
        "bounded",
        "slow",
    ],
)
def test_predecessor_policy_probe_preserves_failure_identity(
    case: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A planned result is not proof, bad predecessor facts fail and a slow plan answers."""
    head = "a" * 40
    registry = "gate_registry_invalid:system/gates.toml"
    report: dict[str, object] = {
        "command": "prove",
        "required_gaps": ["full_proof_requires_execute"],
        "data": {"expected_head": {"expected": head, "current": head, "matches": True}},
    }
    if case == "wrong_head":
        report["data"] = {"expected_head": {"expected": head, "current": "b" * 40, "matches": True}}
    elif case == "invalid_gaps":
        report["required_gaps"] = "full_proof_requires_execute"
    elif case == "registry_invalid":
        report["required_gaps"] = [registry]
    elif case == "bounded":
        # The bound shortened the gaps; only its digest-bound detail names the registry gap.
        detail = tmp_path / "detail.json"
        detail.write_text(json.dumps(report | {"required_gaps": [registry]}), encoding="utf-8")
        digest = f"sha256:{hashlib.sha256(detail.read_bytes()).hexdigest()}"
        size = detail.stat().st_size
        report["bound"] = {"detail": {"path": str(detail), "sha256": digest, "size_bytes": size}}
    payload = "{" if case == "malformed_json" else json.dumps(report)
    monkeypatch.setattr(proof_admission, "git_common_dir", str)
    monkeypatch.setattr(
        proof_admission,
        "current_runtime",
        Mock(return_value=SimpleNamespace(build=object(), python=tmp_path / "runtime-python")),
    )
    monkeypatch.setattr(proof_admission, "invoking_build_identity", object)
    monkeypatch.setattr(
        proof_admission,
        "plan_from_statement",
        Mock(
            return_value=SimpleNamespace(
                commitment=None, policy={"acceptance_purpose": "repository"}
            )
        ),
    )
    answer = SimpleNamespace(stdout=payload, returncode=1)

    def run(_root: Path, command: tuple[str, ...], *, timeout: float, **_: object) -> object:
        # A predecessor plan slower than a tool's deadline still answers within a gate's.
        if case == "slow" and timeout < seconds("gate"):
            raise subprocess.TimeoutExpired(command, timeout)
        return answer

    monkeypatch.setattr(proof_admission, "run_command", run)

    gaps = proof_admission.predecessor_policy_gaps(tmp_path, head, Mock())

    expected = [registry] if case in {"registry_invalid", "bounded"} else []
    assert gaps == (expected or ["predecessor_policy_probe_invalid"])


def _policy_proof_pair(repo: Path, head: str) -> tuple[Attestation, Attestation]:
    current = _issue(repo, head)
    plan = current_proof_plan(repo, expected_head=head)
    former = compile_plan(
        Commitment.model_validate(dict(plan.commitment)),
        Facts.model_validate(plan.facts | {"observed_at": datetime.now(UTC)}),
        plan.nodes,
        policy=dict(plan.policy) | {"former_policy": True},
        prior_attestations=dict(plan.prior_attestations),
    )
    old = reissue_attestation(
        current,
        commitment_digest=former.inputs.commitment,
        facts_digest=former.inputs.facts,
        plan_digest=former.digest,
        policy_digest=former.inputs.policy,
        effect_digest=former.inputs.effect,
    )
    return proof_carrying_plan(current, plan), proof_carrying_plan(old, former)


def test_current_policy_proof_coexists_with_superseded_policy_proof(tmp_path: Path) -> None:
    repo, head = proof_repository(tmp_path / "repo")
    current, old = _policy_proof_pair(repo, head)
    persist_proof_attestation(repo, current)
    persist_proof_attestation(repo, old)

    assert proof_module.proof_for_repository_transition(repo, head) == (current, [])
    assert proof_module.proof_for_repository_transition(repo, head, attestation_id=current.id) == (
        current,
        [],
    )
    assert proof_module.proof_for_repository_transition(repo, head, attestation_id=old.id) == (
        None,
        ["proof_attestation_repository_policy_mismatch"],
    )


def test_superseded_policy_proof_alone_is_insufficient(tmp_path: Path) -> None:
    repo, head = proof_repository(tmp_path / "repo")
    _current, old = _policy_proof_pair(repo, head)
    persist_proof_attestation(repo, old)

    assert proof_module.proof_for_repository_transition(repo, head) == (
        None,
        ["proof_attestation_repository_policy_mismatch"],
    )


def test_admission_names_a_missing_repository_runtime(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A root without the runtime its committed policy needs reports it, not a mismatch."""
    repo, head = proof_repository(tmp_path / "repo")
    persist_proof_attestation(repo, _issue(repo, head))
    compiled = proof_admission.resolve_proof_policies
    missing = "gate_runtime_missing:repository-python"
    monkeypatch.setattr(
        proof_admission,
        "resolve_proof_policies",
        lambda *args, **kwargs: tuple(
            (name, replace(policy, gaps=(*policy.gaps, missing)))
            for name, policy in compiled(*args, **kwargs)
        ),
    )

    assert proof_module.proof_for_repository_transition(repo, head) == (None, [missing])
    assert remediation_for_gaps([missing]) == [
        {
            "gap": missing,
            "kind": "repository_runtime_missing",
            "next_action": (
                "run the repository's bootstrap verb in the admitted worktree, then retry"
            ),
        }
    ]


def test_remediation_names_the_source_mismatch_and_the_unproven_gate() -> None:
    """A reader recovers from the result: the mismatch names its facts, the gate its message."""
    mismatch = remediation_for_gaps(["gate_provider_source_mismatch:release-sbom:ethos.x:y"])[0]
    assert mismatch["kind"] == "provider_source_mismatch"
    assert "data.required_source_commit" in str(mismatch["next_action"])
    assert "data.running_source_commit" in str(mismatch["next_action"])
    assert "data.interpreter" in str(mismatch["next_action"])
    # The gate is the first value, not the gate plus the provider reference.
    assert "gate release-sbom " in str(mismatch["next_action"])
    assert ":ethos.x" not in str(mismatch["next_action"])
    unproven = remediation_for_gaps(["gate_execution_not_proven:release-sbom"])[0]
    assert unproven["kind"] == "gate_execution_not_proven"
    assert "release-sbom" in str(unproven["next_action"])
    assert "artifact" in str(unproven["next_action"])


def test_superseded_policy_proof_does_not_hide_tampered_binding(tmp_path: Path) -> None:
    repo, head = proof_repository(tmp_path / "repo")
    current, old = _policy_proof_pair(repo, head)
    persist_proof_attestation(repo, current)
    persist_proof_attestation(repo, old)
    store_proof(repo, reissue_attestation(old, policy_digest=current.policy_digest))

    assert proof_module.proof_for_repository_transition(repo, head) == (
        None,
        ["proof_policy_digest_stale"],
    )


def test_superseded_policy_proof_does_not_hide_current_conflict(tmp_path: Path) -> None:
    repo, head = proof_repository(tmp_path / "repo")
    current, old = _policy_proof_pair(repo, head)
    persist_proof_attestation(repo, current)
    persist_proof_attestation(repo, old)
    conflict = reissue_attestation(
        current,
        verifier="agent:test:case:current-conflict",
        body=current.payload.body | {"claim": {"objective": "conflict", "verdict": "pass"}},
    )
    persist_proof_attestation(repo, conflict)

    assert proof_module.proof_for_repository_transition(repo, head) == (None, ["contradiction"])


@pytest.mark.parametrize(
    ("case", "gap"),
    frozen_tuple(
        literal_case(
            "kernel.test_proof_admission:parametrize:test_proof_admission_rechecks_live_plan_closure:1"
        )
    ),
)
@pytest.mark.parametrize("cited", [False, True])
def test_proof_admission_rechecks_live_plan_closure(
    tmp_path: Path, case: str, gap: str, *, cited: bool
) -> None:
    """A plan whose head, tree or policy is not the live one is refused in either form."""
    repo, head = proof_repository(tmp_path / "repo")
    valid = _issue(repo, head)
    plan = current_proof_plan(repo, expected_head=head)
    facts = Facts.model_validate(plan.facts | {"observed_at": datetime.now(UTC)})
    if case in {"head", "tree"}:
        facts = facts.model_copy(update={case: "0" * 40})
    policy = dict(plan.policy) | ({"noncanonical": True} if case == "policy" else {})
    forged = compile_plan(
        Commitment.model_validate(dict(plan.commitment)),
        facts,
        plan.nodes,
        policy=policy,
        prior_attestations=dict(plan.prior_attestations),
    )
    if case == "policy":
        with pytest.raises(ValueError, match="proof_plan_binding_mismatch"):
            _issue(repo, head, plan=forged)
    record = proof_carrying_plan(valid, forged)
    store_proof(repo, cite_plan(local_state_root(repo), record, forged) if cited else record)
    assert_selected_proof(repo, head, gap=gap)


@pytest.mark.parametrize("omit", [False, True])
def test_repository_transition_rejects_acceptance_not_bound_to_source(tmp_path, omit):
    """Correct object hashes and green checks cannot validate invented intent."""
    fixture = prepared_work_lane(tmp_path)
    head = git(fixture.worktree, "rev-parse", "HEAD")
    source = current_proof_plan(fixture.worktree, expected_head=head)
    forged = compile_plan(
        None if omit else commitment_fixture(id="change:fixture-change"),
        Facts.model_validate(dict(source.facts) | {"observed_at": datetime.now(UTC)}),
        source.nodes,
        policy=dict(source.policy),
    )
    persist_proof_attestation(fixture.worktree, _issue(fixture.worktree, head, plan=forged))
    observed = proof_module.proof_for_repository_transition(fixture.worktree, head)
    assert observed == (None, ["proof_source_intent_mismatch"])


@pytest.mark.parametrize("named", [False, True])
def test_repository_transition_admits_either_acceptance_encoding_of_its_source(
    tmp_path, monkeypatch, named
):
    """While hooks move to named acceptance identity, either encoding of the exact source lands."""
    fixture = prepared_work_lane(tmp_path)
    head = git(fixture.worktree, "rev-parse", "HEAD")
    source = current_proof_plan(fixture.worktree, expected_head=head)
    carried = load_openspec_commitment(
        fixture.worktree, tree_ref=head, change_id="fixture-change", named=named
    )
    plan = compile_plan(
        carried,
        Facts.model_validate(dict(source.facts) | {"observed_at": datetime.now(UTC)}),
        source.nodes,
        policy=dict(source.policy),
    )
    proof = _issue(fixture.worktree, head, plan=plan)
    persist_proof_attestation(fixture.worktree, proof)
    assert proof_module.proof_for_repository_transition(fixture.worktree, head) == (proof, [])
    assert proof_gaps(fixture.worktree, head) == []
    monkeypatch.setenv("ETHOS_ACTOR", "agent:test:case:agent-test")
    land = ("land", "--apply", "--authorize", "--expect-head", head, "--json")
    assert run_ethos(*land, cwd=fixture.worktree)["verdict"] == "pass"
    assert git(fixture.candidate, "rev-parse", "HEAD") == head


def test_proof_compiles_named_acceptance_identity(tmp_path):
    """Proofs carry requirement and scenario names once every landing hook admits them."""
    fixture = prepared_work_lane(tmp_path)
    head = git(fixture.worktree, "rev-parse", "HEAD")
    named = load_openspec_commitment(
        fixture.worktree, tree_ref=head, change_id="fixture-change", named=True
    )
    plan = current_proof_plan(fixture.worktree, expected_head=head)
    assert plan.inputs.commitment == named.digest()


@pytest.mark.parametrize("archived", [False, True])
def test_repository_proof_cannot_replace_lane_generation_proof(tmp_path, monkeypatch, archived):
    """Repository evidence remains reusable without becoming authoring authority."""
    if archived:
        fixture, head, authoring = _archive_bound_work_proof(tmp_path)
    else:
        fixture = prepared_work_lane(tmp_path)
        head = git(fixture.worktree, "rev-parse", "HEAD")
        authoring = _issue(fixture.worktree, head)
    git(fixture.candidate, "reset", "--hard", head)
    record = _issue(fixture.candidate, head)
    repository_query = partial(
        proof_module.proof_for_repository_transition, fixture.candidate, head
    )
    persist_proof_attestation(fixture.candidate, record)
    if not archived:
        assert proof_gaps(fixture.worktree, head) == ["proof_lane_mismatch"]
        assert repository_query() == (record, [])
    persist_proof_attestation(fixture.worktree, authoring)
    assert proof_gaps(fixture.worktree, head) == []
    assert authoring.facts_digest != record.facts_digest
    assert repository_query() == (min((record, authoring), key=lambda item: item.id), [])
    assert repository_query(attestation_id=record.id) == (record, [])
    missing = None, ["proof_attestation_selection_missing"]
    assert repository_query(attestation_id="0" * 64) == missing
    selected_root, members = proof_admission.read_attestation_set(fixture.candidate)
    monkeypatch.setattr(
        proof_admission,
        "read_attestation_set",
        lambda _: (selected_root, tuple(item for item in members if item.id != record.id)),
    )
    assert repository_query(attestation_id=record.id) == missing


def test_proof_query_compiles_each_exact_source_policy_once(tmp_path, monkeypatch):
    """Share immutable policy work within a query, never across fresh queries."""
    repo, head = proof_repository(tmp_path / "repo")
    persist_proof_attestation(repo, _issue(repo, head))
    measured = Mock(wraps=gate_policy.load_committed_repository_profile)
    monkeypatch.setattr(gate_policy, "load_committed_repository_profile", measured)
    for attempt in range(2):
        assert proof_gaps(repo, head) == []
        assert measured.call_count == attempt + 1


def _archive_bound_work_proof(
    tmp_path: Path, *, omit: bool = False
) -> tuple[WorkLaneFixture, str, Attestation]:
    """Produce actual archive evidence rather than a synthetic archive-shaped claim."""
    fixture = prepared_work_lane(tmp_path)
    head = commit_fixture_file(
        fixture.worktree,
        "openspec/changes/fixture-change/tasks.md",
        "- [x] Exercise fixture lifecycle\n",
        "complete source work",
    )
    persist_proof_attestation(fixture.worktree, _issue(fixture.worktree, head))
    archived = run_ethos_blocked(
        "lane",
        "archive-change",
        "--change",
        "fixture-change",
        "--expect-head",
        head,
        "--apply",
        "--json",
        cwd=fixture.worktree,
    )
    assert archived["required_gaps"] == ["proof_not_proven"], archived
    head = git(fixture.worktree, "rev-parse", "HEAD")
    source = current_proof_plan(fixture.worktree, expected_head=head)
    plan = (
        compile_plan(
            None,
            Facts.model_validate(dict(source.facts) | {"observed_at": datetime.now(UTC)}),
            source.nodes,
            policy=dict(source.policy),
            prior_attestations=mutable_json(source.prior_attestations),
        )
        if omit
        else source
    )
    proof = _issue(fixture.worktree, head, plan=plan)
    persist_proof_attestation(fixture.worktree, proof)
    git(fixture.candidate, "reset", "--hard", head)
    return fixture, head, proof


@pytest.mark.parametrize("omit", [False, True])
def test_repository_transition_observes_one_fresh_archive_proof_set(tmp_path, monkeypatch, omit):
    """Each query uses one current set; archive withdrawal never reuses prior authority."""
    fixture, head, proof = _archive_bound_work_proof(tmp_path, omit=omit)
    monkeypatch.setattr(proof_admission, "leases_by_branch", lambda _root: {})
    observed = Mock(wraps=proof_admission.read_attestation_set)
    monkeypatch.setattr(proof_admission, "read_attestation_set", observed)
    monkeypatch.setattr(archive, "read_attestation_set", lambda _r: pytest.fail("second set read"))
    for attempt in (1, 2):
        selected, gaps = proof_module.proof_for_repository_transition(fixture.candidate, head)
        assert (selected, gaps) == (
            (None, ["proof_source_intent_mismatch"]) if omit else (proof, [])
        )
        assert observed.call_count == attempt
    observed.return_value = ("new selection", (proof,))
    selected, gaps = proof_module.proof_for_repository_transition(fixture.candidate, head)
    assert (selected == proof and not gaps) if omit else (selected is None and gaps)
    assert observed.call_count == 3


@pytest.mark.parametrize("archived", [False, True])
def test_equivalent_proofs_supersede_deterministically_but_conflicts_block(
    tmp_path, monkeypatch, archived
):
    if archived:
        fixture, head, first = _archive_bound_work_proof(tmp_path)
        repo = fixture.candidate
    else:
        repo, head = proof_repository(tmp_path / "repo")
        first = _issue(repo, head)
    monkeypatch.setenv("ETHOS_CHANGE", "fixture-change" if archived else "proof-binding")
    query = partial(
        proof_admission.proof_attestation,
        repo,
        head,
        store=local_state_root(repo),
        repository_transition=True,
    )
    persist_proof_attestation(repo, first)
    later = reissue_attestation(first, issued_at=first.issued_at + timedelta(seconds=1))
    persist_proof_attestation(repo, later)
    compiled = Mock(wraps=proof_admission.admissible_openspec_commitments)
    monkeypatch.setattr(proof_admission, "admissible_openspec_commitments", compiled)
    assert query() == (min((first, later), key=lambda record: record.id), [])
    assert compiled.call_count == 1
    assert query() == (min((first, later), key=lambda record: record.id), [])
    assert compiled.call_count == 2
    assert proof_gaps(repo, head) == []
    monkeypatch.setenv("ETHOS_CHANGE", "missing")
    assert query()[1][0].startswith("proof_source_intent_unavailable:")
    assert query(attestation_id=first.id) == (first, [])
    exact = partial(query, attestation_id=first.id)
    assert exact(change_id="fixture-change" if archived else "proof-binding") == (first, [])
    for invalid in ("missing", ""):
        assert exact(change_id=invalid)[1][0].startswith("proof_source_intent_unavailable:")
    monkeypatch.setenv("ETHOS_CHANGE", "fixture-change" if archived else "proof-binding")
    conflict = reissue_attestation(
        first,
        verifier="agent:test:case:conflict",
        body=first.payload.body | {"claim": {"objective": "conflict", "verdict": "pass"}},
    )
    persist_proof_attestation(repo, conflict)
    assert query() == (None, ["contradiction"])
    assert query(attestation_id=first.id) == (None, ["contradiction"])


@pytest.mark.parametrize("novel", [False, True])
def test_expired_or_other_query_proofs_do_not_pollute_current_authority(
    tmp_path: Path, *, novel: bool
) -> None:
    repo, head = proof_repository(tmp_path / "repo")
    current = _issue(repo, head)
    persist_proof_attestation(repo, current)
    issued = datetime.now(UTC) - timedelta(minutes=2)
    store_proof(
        repo,
        reissue_attestation(
            current,
            issued_at=issued,
            valid_from=issued,
            valid_until=issued + timedelta(minutes=1),
            **({"body": current.payload.body | {"novel_semantics": True}} if novel else {}),
        ),
    )
    assert_selected_proof(repo, head, selected=current)
    store_proof(
        repo, reissue_attestation(current, body=current.payload.body | {"scope": ("workspace",)})
    )
    assert_selected_proof(repo, head, selected=current)


@pytest.mark.parametrize("gap", ["git_common_directory_unavailable", "artifact_store_unreadable"])
def test_proof_gaps_preserves_nonrepository_and_store_failure_distinction(
    tmp_path, monkeypatch, gap
):
    if gap == "git_common_directory_unavailable":
        assert proof_gaps(tmp_path, "a" * 40) == ["attestation_set_repository_invalid"]
    else:
        monkeypatch.setattr(proof_module, "local_state_root", Mock(side_effect=ValueError(gap)))
        with pytest.raises(ValueError, match=gap):
            proof_gaps(tmp_path, "a" * 40)


@pytest.mark.parametrize("generations", [(1, 2), (2, 2)])
def test_a_later_lease_generation_supersedes_a_lanes_earlier_proof(
    tmp_path: Path, generations: tuple[int, int]
) -> None:
    """A handed-off lane lands on its new holder's proof; one generation's verifiers contradict."""
    repo, head = proof_repository(tmp_path / "repo")
    current = _issue(repo, head)
    plan = current_proof_plan(repo, expected_head=head)

    def proved(generation: int, verifier: str) -> Attestation:
        lease = {"lane_ref": "work/handoff", "generation": generation, "holder_ref": verifier}
        values = dict(plan.facts.get("values") or {}) | {"lease_generation": lease}
        facts = plan.facts | {"values": values, "observed_at": datetime.now(UTC)}
        moved = compile_plan(
            Commitment.model_validate(dict(plan.commitment)),
            Facts.model_validate(facts),
            plan.nodes,
            policy=dict(plan.policy),
            prior_attestations=dict(plan.prior_attestations),
        )
        return proof_carrying_plan(reissue_attestation(current, verifier=verifier), moved)

    first, second = (
        proved(number, f"agent:test:case:holder-{i}") for i, number in enumerate(generations)
    )
    persist_proof_attestation(repo, first)
    persist_proof_attestation(repo, second)
    expected = (second, []) if generations[0] < generations[1] else (None, ["contradiction"])
    assert proof_module.proof_for_repository_transition(repo, head) == expected
