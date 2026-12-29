"""Native signature-repair admission, recovery and selected-ref invariants."""

import json
from datetime import UTC
from datetime import datetime

import pytest
from filelock import FileLock

import ethos.adapters.mutation.accepted.signature as repair
import ethos.adapters.repo.commit.history as history
from ethos.adapters.admission.ref_intent import write_ref_intent
from ethos.adapters.admission.ref_move_policy import signature_repair_ref_report
from ethos.adapters.repo.attestation_set import ATTESTATION_SET_REF
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.repo.commit.creation import create_signed_payload
from ethos.adapters.repo.commit.signature import observe_signature_effects
from ethos.adapters.repo.commit.signature import signature_plan
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git_object import commit_payload
from ethos.adapters.repo.trust_anchor.verification import verify_commit_trust
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.plan import GitEffect
from ethos.contracts.plan import GitRefUpdate
from ethos.contracts.plan import compile_git_effect_plan
from ethos.contracts.semantic import Attestation
from ethos.contracts.semantic import Facts
from ethos.contracts.semantic import canonical_json_digest
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.governed_repository import git
from tests.support.runtime_scenarios import install_fixture_hook_runtime
from tests.support.semantic import attestation_fixture
from tests.support.signature import interrupted_signature
from tests.support.signature import resign
from tests.support.signature import signature_repository


def _apply(repo, old, **selected):
    """Apply the authorized repair of one head."""
    return resign(repo, old, apply=True, authorized=True, **selected)


def _observe_at(boundary, repo, old, records):
    """Judge the recorded evidence at the public repair or at the ref transaction hook."""
    if boundary == "public":
        return _apply(repo, old)
    result = next(item for item in records if item.predicate == "effect:commit-signature")
    new = result.payload.body["replacement"]
    assert result.plan_digest is not None
    write_ref_intent(
        root=repo,
        ref_name="refs/heads/dev",
        update=GitRefUpdate(expected=old, desired=new),
        operation="commit.identity-replace",
        plan_digest=result.plan_digest,
    )
    return signature_repair_ref_report(repo, "refs/heads/dev", old, new)


@pytest.mark.parametrize("coupled", [False, True])
def test_repair_has_readonly_readiness_and_exact_selected_effects(tmp_path, monkeypatch, coupled):
    repo, old, candidate = signature_repository(tmp_path, coupled=coupled)
    before = git(repo, "show-ref"), read_attestation_set(repo), (repo / ".git/index").read_bytes()
    ready = resign(repo, old)
    assert (ready["verdict"], ready["state"]) == ("pass", "ready_to_repair")
    coordinates = ready["coordinates"]
    assert isinstance(coordinates, dict)
    assert coordinates["common_dir"] == str(git_common_dir(repo))
    assert (
        git(repo, "show-ref"),
        read_attestation_set(repo),
        (repo / ".git/index").read_bytes(),
    ) == before

    applied = _apply(repo, old)

    assert (applied["verdict"], applied["state"]) == ("pass", "signature_repaired")
    new = applied["head"]
    assert isinstance(new, str)
    assert new != old
    assert commit_payload(repo, old) == commit_payload(repo, new)
    assert verify_commit_trust(repo, new)["verdict"] == "pass"
    assert git(repo, "rev-parse", "dev") == git(candidate, "rev-parse", "HEAD") == new
    assert git(repo, "rev-parse", "main") == (new if coupled else old)
    assert str(applied["next_action"]).endswith(f"--expect-head {new} --json")
    monkeypatch.setattr(
        repair, "prepare_history_repair", lambda *_a, **_k: pytest.fail("must not repeat signing")
    )
    replay = _apply(repo, old)
    assert replay["state"] == "signature_repaired"
    assert replay["head"] == new


@pytest.mark.parametrize("case", ["unauthorized", "dirty", "wrong-head", "wrong-actor"])
def test_repair_rejects_before_signing(tmp_path, monkeypatch, case):
    repo, old, _candidate = signature_repository(tmp_path)
    if case == "dirty":
        (repo / "README.md").write_text("unaccepted\n")
    if case == "wrong-actor":
        monkeypatch.delenv("ETHOS_ACTOR")
    monkeypatch.setattr(repair, "prepare_history_repair", lambda *_a, **_k: pytest.fail("signed"))
    head = "0" * 40 if case == "wrong-head" else old
    result = resign(repo, head, apply=True, authorized=case != "unauthorized")
    assert result["verdict"] == "block"
    assert git(repo, "rev-parse", "dev") == old


def test_repair_passes_installed_hooks_without_candidate_at_replacement(tmp_path):
    repo, old, candidate = signature_repository(tmp_path, coupled=True)
    install_fixture_hook_runtime(repo)
    result = _apply(repo, old)
    assert (result["verdict"], result["state"]) == ("pass", "signature_repaired"), result
    assert git(repo, "rev-parse", "dev") == git(candidate, "rev-parse", "HEAD") == result["head"]


def test_repair_keeps_unrelated_candidate_and_independent_release(tmp_path):
    repo, old, candidate = signature_repository(tmp_path)
    (candidate / "README.md").write_text("candidate work\n")
    git(candidate, "add", "README.md")
    git(candidate, "commit", "-m", "fix: independent candidate")
    other = git(candidate, "rev-parse", "HEAD")
    result = _apply(repo, old)
    assert result["state"] == "signature_repaired"
    assert git(candidate, "rev-parse", "HEAD") == other
    assert git(repo, "rev-parse", "main") == old


def test_repair_supports_local_only_without_candidate_or_release_refs(tmp_path):
    repo, old, candidate = signature_repository(tmp_path)
    git(repo, "worktree", "remove", str(candidate))
    git(repo, "branch", "-D", "candidate/dev", "main")
    result = _apply(repo, old)
    assert result["state"] == "signature_repaired", result
    assert git(repo, "for-each-ref", "--format=%(refname)", "refs/heads") == "refs/heads/dev"
    assert git(repo, "remote") == ""


@pytest.mark.parametrize("failure", ["result-write", "after-cas", "worktree-observation"])
def test_repair_recovers_observed_results_without_repeating_effects(tmp_path, monkeypatch, failure):
    repo, old, _candidate = signature_repository(tmp_path)
    signed = []
    native_sign = history.create_signed_payload

    def sign(*args, **kwargs):
        signed.append(native_sign(*args, **kwargs))
        return signed[-1]

    monkeypatch.setattr(history, "create_signed_payload", sign)
    target = (
        "record_attestations"
        if failure == "result-write"
        else ("execute_git_effect" if failure == "after-cas" else "sync_ref_worktrees")
    )
    native = getattr(repair, target)
    failed = False

    def interrupt(*args, **kwargs):
        nonlocal failed
        if failed:
            return native(*args, **kwargs)
        if failure == "after-cas":
            native(*args, **kwargs)
        failed = True
        error = "injected acknowledgement loss"
        raise OSError(error)

    monkeypatch.setattr(repair, target, interrupt)
    first = _apply(repo, old)
    assert first["verdict"] != "pass"
    assert len(signed) == 1
    assert first["replacement"] == signed[0]
    effects = first["effects"]
    assert isinstance(effects, dict)
    assert effects["signed_object"] == "observed"
    assert effects["selected_refs"] == ("pending" if failure == "result-write" else "observed")
    assert all(
        item["state"] == ("pending" if failure == "result-write" else "observed")
        for item in effects["worktrees"]
    )
    monkeypatch.setattr(repair, target, native)
    result = _apply(repo, old)
    assert (result["verdict"], result["state"]) == ("pass", "signature_repaired")
    assert signed == [result["head"]]


def test_signature_plan_is_stable_after_canonical_record_roundtrip(tmp_path):
    repo, old, _candidate = signature_repository(tmp_path)
    ready = resign(repo, old)
    new = create_signed_payload(repo, commit_payload(repo, old))
    coordinates = ready["coordinates"]
    assert isinstance(coordinates, dict)
    original = signature_plan(repo, coordinates, new)
    recovered = signature_plan(repo, json.loads(json.dumps(coordinates, sort_keys=True)), new)
    assert original.model_dump(mode="json") == recovered.model_dump(mode="json")


def test_repair_rejects_relocated_git_common_directory_before_recovery(tmp_path, monkeypatch):
    repo, old, candidate = signature_repository(tmp_path)
    git(repo, "worktree", "remove", str(candidate))
    git(repo, "branch", "-D", "candidate/dev")
    records = interrupted_signature(repo, old, monkeypatch)
    moved = tmp_path / "relocated-git"
    git(repo, "init", "--separate-git-dir", str(moved), str(repo))
    assert read_attestation_set(repo)[1] == records
    before = git(repo, "show-ref")
    result = _apply(repo, old)
    assert result["verdict"] == "block", result
    assert result["required_gaps"] == ["signature_repair_coordinates_mismatch"]
    assert git(repo, "show-ref") == before


@pytest.mark.parametrize("boundary", ["public", "hook"])
@pytest.mark.parametrize(
    "field",
    [
        "repository",
        "policy_sha256",
        "payload_sha256",
        "plan_digest",
        "plan_digest_body",
        "plan_stored",
    ],
)
def test_repair_rejects_reissued_evidence_at_both_effect_boundaries(
    tmp_path, monkeypatch, boundary, field
):
    repo, old, _candidate = signature_repository(tmp_path)
    records = interrupted_signature(repo, old, monkeypatch)
    altered = []
    for item in records:
        value = item.model_dump(mode="json", exclude={"id"})
        body = value["payload"]["body"]
        if field == "plan_digest":
            if item.predicate == "effect:commit-signature":
                value["plan_digest"] = "0" * 64
        elif field == "plan_digest_body":
            if item.predicate == "effect:commit-signature":
                body["plan_digest"] = "0" * 64
        elif field == "plan_stored":
            if item.predicate == "effect:commit-signature":
                plan = signature_plan(repo, body["coordinates"], body["replacement"]).model_dump(
                    mode="json"
                )
                policy, facts = dict(plan["policy"]), dict(plan["facts"])
                policy["actor"] = "unrelated"
                reissued = compile_git_effect_plan(
                    None,
                    Facts.model_validate(
                        facts
                        | {
                            "observed_at": datetime.now(UTC),
                            "source_refs": tuple(facts["source_refs"]),
                        }
                    ),
                    prior_attestations=plan["prior_attestations"],
                    policy=policy,
                    effect=GitEffect.model_validate(plan["effect"]),
                )
                body["plan"] = reissued.model_dump(mode="json")
        else:
            body["coordinates"][field] = "0" * 64
            digest = canonical_json_digest(body["coordinates"])
            value.update(subject=f"signature-repair:{digest}", facts_digest=digest)
            value["policy_digest"] = body["coordinates"]["policy_sha256"]
        altered.append(Attestation.issue(value))
    # Corrupt only this isolated native repository's selected evidence, not production state.
    git(repo, "update-ref", "-d", ATTESTATION_SET_REF)
    record_attestations(repo, tuple(altered))
    before = git(repo, "show-ref"), (repo / ".git/index").read_bytes()
    observed = _observe_at(boundary, repo, old, tuple(altered))
    assert observed is not None
    assert observed["verdict"] == "block", observed
    assert (git(repo, "show-ref"), (repo / ".git/index").read_bytes()) == before


@pytest.mark.parametrize("coordinates", [None, "malformed", [], {"root": "missing-fields"}])
def test_repair_malformed_evidence_is_a_structured_rejection(tmp_path, monkeypatch, coordinates):
    repo, old, _candidate = signature_repository(tmp_path)
    monkeypatch.setenv("ETHOS_ACTOR", "fixture")
    now = datetime.now(UTC)
    record_attestations(
        repo,
        (
            attestation_fixture(
                predicate="observation:signature-repair-attempt",
                verifier="fixture",
                subject="signature-repair:malformed",
                issued_at=now,
                valid_from=now,
                facts_digest="0" * 64,
                payload_kind="observation:signature-repair-attempt",
                payload_body={"coordinates": coordinates},
            ),
        ),
    )
    observed = resign(repo, old)
    assert observed["verdict"] == "block", observed
    assert observed["required_gaps"] == ["signature_repair_evidence_invalid"]


@pytest.mark.parametrize("boundary", ["public", "hook"])
@pytest.mark.parametrize("change", ["dirty-worktree", "omitted-worktree", "unselected-ref"])
def test_repair_rejects_fresh_worktree_or_recompiled_scope_drift(
    tmp_path, monkeypatch, boundary, change
):
    repo, old, candidate = signature_repository(tmp_path)
    records = interrupted_signature(repo, old, monkeypatch)
    if change == "dirty-worktree":
        (candidate / "README.md").write_text("unaccepted change\n")
    else:
        altered = []
        for item in records:
            value = item.model_dump(mode="json", exclude={"id"})
            body = value["payload"]["body"]
            if change == "omitted-worktree":
                body["coordinates"]["worktrees"] = []
            else:
                body["coordinates"]["refs"]["refs/heads/main"] = old
            digest = canonical_json_digest(body["coordinates"])
            value.update(subject=f"signature-repair:{digest}", facts_digest=digest)
            if item.predicate == "effect:commit-signature":
                plan = signature_plan(repo, body["coordinates"], body["replacement"])
                body.update(plan=plan.model_dump(mode="json"), plan_digest=plan.digest)
                value["plan_digest"] = plan.digest
            altered.append(Attestation.issue(value))
        git(repo, "update-ref", "-d", ATTESTATION_SET_REF)
        record_attestations(repo, tuple(altered))
        records = tuple(altered)
    before = git(repo, "show-ref"), (candidate / "README.md").read_bytes()
    observed = _observe_at(boundary, repo, old, records)
    assert observed is not None
    assert observed["verdict"] == "block", observed
    assert (git(repo, "show-ref"), (candidate / "README.md").read_bytes()) == before


def test_repair_result_stores_the_plan_digest_without_the_plan_copy(tmp_path, monkeypatch):
    """A RESULT keeps the coordinates and the plan digest; the plan recompiles from them."""
    repo, old, _candidate = signature_repository(tmp_path)
    records = interrupted_signature(repo, old, monkeypatch)
    result = next(item for item in records if item.predicate == "effect:commit-signature")
    assert "plan" not in result.payload.body
    assert result.payload.body["plan_digest"] == result.plan_digest
    assert result.plan_digest
    applied = _apply(repo, old)
    assert applied["verdict"] == "pass", applied


def test_repair_accepts_an_old_result_that_carries_the_plan(tmp_path, monkeypatch):
    """A record written with the plan copy still validates when it equals the recompiled plan."""
    repo, old, _candidate = signature_repository(tmp_path)
    records = interrupted_signature(repo, old, monkeypatch)
    altered = []
    for item in records:
        value = item.model_dump(mode="json", exclude={"id"})
        body = value["payload"]["body"]
        if item.predicate == "effect:commit-signature":
            plan = signature_plan(repo, body["coordinates"], body["replacement"])
            body["plan"] = plan.model_dump(mode="json")
        altered.append(Attestation.issue(value))
    git(repo, "update-ref", "-d", ATTESTATION_SET_REF)
    record_attestations(repo, tuple(altered))
    applied = _apply(repo, old)
    assert applied["verdict"] == "pass", applied


def test_repair_lock_contention_is_waiting_not_an_unknown_effect(tmp_path):
    repo, old, _candidate = signature_repository(tmp_path)
    lock = local_state_root(repo) / "signature-repair.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    before = git(repo, "show-ref")
    with FileLock(str(lock)):
        result = _apply(repo, old)
    assert result["verdict"] == "block"
    assert result["state"] == "waiting"
    assert result["required_gaps"] == ["signature_repair_in_progress"]
    assert git(repo, "show-ref") == before


def test_signature_effect_observation_failure_preserves_unknown_without_mutation(tmp_path):
    repo, old, _candidate = signature_repository(tmp_path)
    ready = resign(repo, old)
    coordinates = ready["coordinates"]
    assert isinstance(coordinates, dict)
    before = git(repo, "show-ref")
    malformed = coordinates | {"refs": None}
    observed = observe_signature_effects(repo, malformed, "")
    assert observed["selected_refs"] == "unknown"
    assert observed["signed_object"] == "unknown"
    assert observed["observation_error"]
    assert git(repo, "show-ref") == before


def test_signature_hook_rejects_intent_without_recorded_result(tmp_path):
    repo, old, _candidate = signature_repository(tmp_path)
    new = create_signed_payload(repo, commit_payload(repo, old))
    write_ref_intent(
        root=repo,
        ref_name="refs/heads/dev",
        update=GitRefUpdate(expected=old, desired=new),
        operation="commit.identity-replace",
        plan_digest="0" * 64,
    )
    before = git(repo, "show-ref")
    observed = signature_repair_ref_report(repo, "refs/heads/dev", old, new)
    assert observed is not None
    assert observed["verdict"] == "block"
    assert observed["required_gaps"] == ["signature_repair_effect_evidence_missing"]
    assert git(repo, "show-ref") == before


def test_an_untrusted_signer_moves_no_ref(tmp_path):
    repo, old, _candidate = signature_repository(tmp_path)
    (tmp_path / "trust/allowed-signers").write_text("")
    result = _apply(repo, old)
    assert result["required_gaps"] == ["history_repair_signature_untrusted"], result
    effects = result["effects"]
    assert isinstance(effects, dict)
    assert effects["selected_refs"] == "pending"
    assert git(repo, "rev-parse", "HEAD") == old


def test_an_interrupted_signing_continues_only_for_its_actor(tmp_path, monkeypatch):
    repo, old, _candidate = signature_repository(tmp_path)

    def interrupt(*_args, **_kwargs):
        error = "injected signing result loss"
        raise OSError(error)

    with monkeypatch.context() as scope:
        scope.setattr(repair, "prepare_history_repair", interrupt)
        assert _apply(repo, old)["verdict"] == "unknown"
    with monkeypatch.context() as scope:
        scope.setenv("ETHOS_ACTOR", "another-authorized-maintainer")
        denied = _apply(repo, old)
    assert (denied["verdict"], denied["required_gaps"]) == (
        "block",
        ["signature_repair_actor_mismatch"],
    )
    assert git(repo, "rev-parse", "HEAD") == old
    assert _apply(repo, old)["state"] == "signature_repaired"


def test_a_repair_without_a_record_names_its_corrections(tmp_path):
    """An unsigned tip alone selects nothing; the refusal names the correction that signs it."""
    repo, old, _candidate = signature_repository(tmp_path)
    before = git(repo, "show-ref")
    request = ("lane", "repair-signature", "--expect-head", old, "--apply", "--authorize")
    refused = run_ethos_blocked(*request, "--json", cwd=repo)
    assert refused["required_gaps"] == ["history_repair_corrections_required"]
    assert f'--corrections <file: {{"{old}": {{"resign": true}}}}>' in refused["next_action"]
    assert git(repo, "show-ref") == before
