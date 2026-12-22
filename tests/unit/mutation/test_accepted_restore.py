"""Accepted ref restore: attested-head selection, hook admission and the recorded effect."""

import os
import subprocess
from datetime import timedelta
from typing import TYPE_CHECKING
from typing import Any

import pytest
from filelock import FileLock

import ethos.adapters.mutation.accepted.restore as restore_module
import ethos.adapters.repo.commit.provenance as provenance
from ethos.adapters.actor import process_actor
from ethos.adapters.admission.git_admission import ref_move_admission_report
from ethos.adapters.admission.ref_intent import claim_ref_intent
from ethos.adapters.admission.ref_intent import write_ref_intent
from ethos.adapters.admission.ref_move_policy import accepted_restore_ref_report
from ethos.adapters.mutation.accepted.restore import restore_accepted
from ethos.adapters.mutation.accepted.restore import restore_record
from ethos.adapters.repo.attestation_lifetime import lifetime
from ethos.adapters.repo.attestation_set import read_attestation_set
from ethos.adapters.repo.attestation_set import record_attestation_once
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.repo.commit.accepted_restore import restore_plan
from ethos.adapters.repo.commit.accepted_restore import restore_record_coordinates
from ethos.adapters.repo.commit.accepted_restore import validate_restore_coordinates
from ethos.adapters.repo.commit.accepted_restore import validate_restore_result
from ethos.adapters.repo.commit.provenance import accepted_provenance_heads
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.plan import GitRefUpdate
from tests.support import proof as proof_fixture
from tests.support.ethos_cli_runner import run_ethos
from tests.support.ethos_cli_runner import run_ethos_blocked
from tests.support.governed_repository import RepositorySpec
from tests.support.governed_repository import apply_accepted_closeout
from tests.support.governed_repository import build
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.governed_repository import init_repo_with_candidate
from tests.support.semantic import attestation_fixture

if TYPE_CHECKING:
    from pathlib import Path


def _accepted_worktree(repository: Path) -> Path:
    return repository.parent / f"{repository.name}-accepted"


def _close_out(repository: Path, candidate: Path, relative: str, message: str) -> str:
    head = commit_fixture_file(candidate, relative, f"{relative}\n", message)
    proof_fixture.seed_executed_proof(candidate, head)
    before = git(repository, "rev-parse", "dev")
    apply_accepted_closeout(repository, before, head)
    return head


def restore_fixture(tmp_path: Path) -> tuple[Path, str, str]:
    """Return the accepted worktree at an unattested head, the attested head and that head."""
    fixture = build(
        RepositorySpec(adoption="governance", candidate=True, runtime=True),
        tmp_path / "repo",
    )
    git(fixture.repository, "checkout", "--detach", "dev")
    good = _close_out(fixture.repository, fixture.candidate, "notes/accepted.txt", "feat: accepted")
    accepted = _accepted_worktree(fixture.repository)
    assert git(accepted, "rev-parse", "dev") == good
    bad = commit_fixture_file(accepted, "notes/local.txt", "local\n", "wip: unattested commit")
    assert git(accepted, "rev-parse", "dev") == bad
    return accepted, good, bad


def test_restore_preview_and_apply_move_the_accepted_ref_to_the_attested_head(tmp_path):
    accepted, good, bad = restore_fixture(tmp_path)
    before = read_attestation_set(accepted)

    preview = restore_accepted(root=accepted, expect_head=bad)

    assert (preview["verdict"], preview["state"]) == ("pass", "ready_to_restore"), preview
    assert preview["head"] == bad
    assert preview["attested_head"] == good
    assert preview["coordinates"]["old"] == bad
    assert preview["coordinates"]["attested"] == good
    assert str(preview["next_action"]).endswith(f"--expect-head {bad} --apply --authorize --json")
    assert git(accepted, "rev-parse", "dev") == bad
    assert read_attestation_set(accepted) == before

    applied = restore_accepted(root=accepted, expect_head=bad, apply=True, authorized=True)

    assert (applied["verdict"], applied["state"]) == ("pass", "accepted_restored"), applied
    assert applied["head"] == good
    assert applied["previous_head"] == bad
    assert git(accepted, "rev-parse", "dev") == good
    assert not (accepted / "notes/local.txt").exists()
    attestations = read_attestation_set(accepted)[1]
    restore_records = [item for item in attestations if item.predicate == "effect:accepted-restore"]
    assert len(restore_records) == 1
    assert lifetime(restore_records[0]) == ("lineage", f"accepted:{good}")

    again = restore_accepted(root=accepted, expect_head=good)
    assert again["verdict"] == "block"
    assert "accepted_head_already_attested" in again["required_gaps"]


def test_raw_rewrite_to_the_attested_head_stays_refused_by_the_installed_hook(tmp_path):
    accepted, good, bad = restore_fixture(tmp_path)

    completed = subprocess.run(
        ["git", "-C", str(accepted), "update-ref", "refs/heads/dev", good],
        capture_output=True,
        text=True,
        check=False,
        env=os.environ.copy(),
    )

    assert completed.returncode != 0
    assert git(accepted, "rev-parse", "dev") == bad


def test_restore_selects_the_latest_attested_accepted_head(tmp_path):
    fixture = build(
        RepositorySpec(adoption="governance", candidate=True, runtime=True),
        tmp_path / "repo",
    )
    git(fixture.repository, "checkout", "--detach", "dev")
    first = _close_out(fixture.repository, fixture.candidate, "notes/first.txt", "feat: first")
    accepted = _accepted_worktree(fixture.repository)
    git(fixture.repository, "worktree", "remove", str(accepted))
    second = _close_out(fixture.repository, fixture.candidate, "notes/second.txt", "feat: second")
    assert git(accepted, "rev-parse", "dev") == second
    bad = commit_fixture_file(accepted, "notes/local.txt", "local\n", "wip: unattested commit")

    preview = restore_accepted(root=accepted, expect_head=bad)

    assert preview["attested_head"] == second
    assert preview["attested_head"] != first


def test_restore_refuses_mismatched_head_and_missing_authorization(tmp_path):
    accepted, good, bad = restore_fixture(tmp_path)

    wrong = restore_accepted(root=accepted, expect_head=good)

    assert wrong["verdict"] == "block"
    assert "accepted_restore_head_mismatch" in wrong["required_gaps"]

    unauthorized = restore_accepted(root=accepted, expect_head=bad, apply=True)

    assert unauthorized["verdict"] == "block"
    assert unauthorized["required_gaps"] == ["authorization_required"]
    assert git(accepted, "rev-parse", "dev") == bad


def test_restore_refuses_without_an_attested_head_or_a_dirty_worktree(tmp_path):
    repo, _candidate = init_repo_with_candidate(tmp_path / "fresh")
    untracked = restore_accepted(root=repo, expect_head=git(repo, "rev-parse", "dev"))
    assert untracked["verdict"] == "block"
    assert "accepted_restore_no_attested_head" in untracked["required_gaps"]

    accepted, _good, bad = restore_fixture(tmp_path / "dirty")
    (accepted / "README.md").write_text("edited\n", encoding="utf-8")
    dirty = restore_accepted(root=accepted, expect_head=bad)
    assert dirty["verdict"] == "block"
    assert any(gap.startswith("accepted_restore_worktree_dirty") for gap in dirty["required_gaps"])


def test_public_restore_command_previews_and_applies_under_authorization(tmp_path):
    accepted, good, bad = restore_fixture(tmp_path)

    ready = run_ethos("lane", "restore-accepted", "--expect-head", bad, "--json", cwd=accepted)
    assert ready["state"] == "ready_to_restore"
    assert ready["data"]["attested_head"] == good
    denied = run_ethos_blocked(
        "lane", "restore-accepted", "--expect-head", bad, "--apply", "--json", cwd=accepted
    )
    assert denied["required_gaps"] == ["authorization_required"]
    done = run_ethos(
        "lane",
        "restore-accepted",
        "--expect-head",
        bad,
        "--apply",
        "--authorize",
        "--json",
        cwd=accepted,
    )
    assert done["state"] == "accepted_restored"
    assert git(accepted, "rev-parse", "dev") == good


def test_public_restore_command_requires_an_expected_head(tmp_path):
    repo = init_git_repo(tmp_path / "repo")

    blocked = run_ethos("lane", "restore-accepted", "--json", cwd=repo)
    assert (blocked["verdict"], blocked["required_gaps"]) == ("block", ["expect_head_required"])


def test_restore_reports_an_unreadable_state_without_its_path(tmp_path):
    accepted, _good, bad = restore_fixture(tmp_path)
    lock = local_state_root(accepted) / "accepted-restore.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.mkdir()

    refused = restore_accepted(root=accepted, expect_head=bad, apply=True, authorized=True)

    assert refused["verdict"] == "block"
    assert refused["required_gaps"] == ["accepted_restore_unreadable:EISDIR"]
    assert refused["error"] == {"cause": "accepted_restore_unreadable:EISDIR"}


def test_restore_of_a_missing_root_reports_the_spawn_failure(tmp_path):
    missing = tmp_path / "missing"

    refused = restore_accepted(root=missing, expect_head="0" * 40)

    assert refused["verdict"] == "block"
    assert refused["state"] == "blocked"
    assert refused["head"] == ""
    assert refused["previous_head"] == "0" * 40
    assert refused["required_gaps"] == ["git_process_spawn_failed"]
    assert isinstance(refused["error"], dict)
    assert refused["error"]["code"] == "git_process_spawn_failed"


def test_restore_recovers_a_ref_moved_before_its_effect_record_was_saved(tmp_path):
    accepted, good, bad = restore_fixture(tmp_path)
    coordinates = restore_accepted(root=accepted, expect_head=bad)["coordinates"]
    plan = restore_plan(accepted, coordinates)
    record_attestation_once(accepted, restore_record(coordinates, plan))
    intent = {
        "root": accepted,
        "ref_name": "refs/heads/dev",
        "update": GitRefUpdate(expected=bad, desired=good),
        "operation": "accepted.restore",
        "plan_digest": plan.digest,
    }
    write_ref_intent(**intent)
    claim_ref_intent(**intent, phase="prepared")
    git(accepted, "update-ref", "refs/heads/dev", good, bad)

    resumed = restore_accepted(root=accepted, expect_head=good, apply=True, authorized=True)

    assert resumed["verdict"] == "pass", resumed.get("required_gaps")
    assert resumed["state"] == "accepted_restored"
    assert resumed["head"] == good
    assert resumed["previous_head"] == bad
    assert not (accepted / "notes/local.txt").exists()
    effects = [
        item
        for item in read_attestation_set(accepted)[1]
        if item.predicate == "effect:git-ref-update" and item.plan_digest == plan.digest
    ]
    assert len(effects) == 1
    assert effects[0].payload.body["result"]["state"] == "recovered"


def test_restore_hook_admits_only_the_recorded_move(tmp_path):
    accepted, good, bad = restore_fixture(tmp_path)
    applied = restore_accepted(root=accepted, expect_head=bad, apply=True, authorized=True)
    assert applied["verdict"] == "pass", applied
    record = next(
        item
        for item in read_attestation_set(accepted)[1]
        if item.predicate == "effect:accepted-restore"
    )
    assert record.plan_digest is not None
    other = git(
        accepted, "commit-tree", f"{good}^{{tree}}", "-p", good, "-m", "feat: other accepted head"
    )

    other_move = ref_move_admission_report(
        root=accepted, ref_name="refs/heads/dev", old_value=good, new_value=other
    )
    assert other_move["verdict"] == "block"
    assert "accepted_advance_not_candidate_validated" in other_move["required_gaps"]

    update = GitRefUpdate(expected=good, desired=other)
    write_ref_intent(
        root=accepted,
        ref_name="refs/heads/dev",
        update=update,
        operation="accepted.restore",
        plan_digest="0" * 64,
    )
    missing = accepted_restore_ref_report(accepted, "refs/heads/dev", good, other)
    assert missing is not None
    assert missing["verdict"] == "block"
    assert missing["required_gaps"] == ["accepted_restore_effect_evidence_missing"]

    other_binding = git(
        accepted, "commit-tree", f"{good}^{{tree}}", "-p", good, "-m", "feat: other binding"
    )
    write_ref_intent(
        root=accepted,
        ref_name="refs/heads/dev",
        update=GitRefUpdate(expected=good, desired=other_binding),
        operation="accepted.restore",
        plan_digest=record.plan_digest,
    )
    mismatched = accepted_restore_ref_report(accepted, "refs/heads/dev", good, other_binding)
    assert mismatched is not None
    assert mismatched["verdict"] == "block"
    assert mismatched["required_gaps"] == ["accepted_restore_effect_binding_invalid"]

    write_ref_intent(
        root=accepted,
        ref_name="refs/heads/dev",
        update=GitRefUpdate(expected=bad, desired=good),
        operation="accepted.restore",
        plan_digest=record.plan_digest,
    )
    admitted = accepted_restore_ref_report(accepted, "refs/heads/dev", bad, good)
    assert admitted is not None
    assert admitted["verdict"] == "pass", admitted

    write_ref_intent(
        root=accepted,
        ref_name="refs/heads/dev",
        update=GitRefUpdate(expected=good, desired=bad),
        operation="accepted.restore",
        plan_digest=record.plan_digest,
    )
    replayed = accepted_restore_ref_report(accepted, "refs/heads/dev", good, bad)
    assert replayed is not None
    assert replayed["verdict"] == "block"
    assert replayed["required_gaps"] == ["accepted_restore_effect_binding_invalid"]


def test_attested_heads_include_a_completed_signature_repair(tmp_path, monkeypatch):
    accepted, good, bad = restore_fixture(tmp_path)
    good_head = accepted_provenance_heads(
        accepted, accepted_ref="refs/heads/dev", candidate_ref="refs/heads/candidate/dev"
    )
    closing = next(item for head, _provenance, item in good_head if head == good)
    repaired = git(
        accepted, "commit-tree", f"{good}^{{tree}}", "-p", good, "-m", "feat: repaired identity"
    )
    stamp = closing.issued_at + timedelta(seconds=1)
    repair = attestation_fixture(
        predicate="effect:commit-signature",
        verifier=closing.verifier,
        subject=f"signature-repair:{repaired}",
        issued_at=stamp,
        payload_kind="effect:commit-signature",
        payload_body={"replacement": repaired},
        evidence_refs=(f"git:{repaired}",),
    )
    record_attestations(accepted, (repair,))

    def completed(_root: Path, *, new: str, **_: Any) -> dict[str, object] | None:
        if new != repaired:
            return None
        return {
            "old": good,
            "refs": {"refs/heads/dev": good},
            "mapping": {good: repaired},
            "attestation_id": repair.id,
        }

    monkeypatch.setattr(provenance, "completed_signature_repair", completed)

    preview = restore_accepted(root=accepted, expect_head=bad)

    assert preview["verdict"] == "pass", preview
    assert preview["attested_head"] == repaired


def test_restore_hook_admits_the_compensation_reversal_before_the_effect_record(tmp_path):
    accepted, good, bad = restore_fixture(tmp_path)
    coordinates = restore_accepted(root=accepted, expect_head=bad)["coordinates"]
    plan = restore_plan(accepted, coordinates)
    record_attestation_once(accepted, restore_record(coordinates, plan))

    for old, new in ((bad, good), (good, bad)):
        write_ref_intent(
            root=accepted,
            ref_name="refs/heads/dev",
            update=GitRefUpdate(expected=old, desired=new),
            operation="accepted.restore",
            plan_digest=plan.digest,
        )
        admitted = accepted_restore_ref_report(accepted, "refs/heads/dev", old, new)
        assert admitted is not None
        assert admitted["verdict"] == "pass", admitted


def test_restore_resumes_a_worktree_sync_left_after_the_ref_moved(tmp_path, monkeypatch):
    accepted, good, bad = restore_fixture(tmp_path)
    original = restore_module.sync_ref_worktrees

    def failed(*_: Any, **__: Any) -> dict[str, object]:
        return {"worktree_sync": "failed", "worktrees": []}

    monkeypatch.setattr(restore_module, "sync_ref_worktrees", failed)
    partial = restore_accepted(root=accepted, expect_head=bad, apply=True, authorized=True)
    assert partial["verdict"] == "block", partial
    assert partial["state"] == "partial_transition"
    assert partial["required_gaps"] == [f"accepted_restore_worktree_sync_failed:{accepted}"]
    assert partial["head"] == good
    assert str(partial["next_action"]).endswith(f"--expect-head {good} --apply --authorize --json")
    assert git(accepted, "rev-parse", "dev") == good

    monkeypatch.setattr(restore_module, "sync_ref_worktrees", original)
    resumed = restore_accepted(root=accepted, expect_head=good, apply=True, authorized=True)
    assert (resumed["verdict"], resumed["state"]) == ("pass", "accepted_restored"), resumed
    assert resumed["head"] == good
    assert resumed["previous_head"] == bad
    assert not (accepted / "notes/local.txt").exists()
    attestations = read_attestation_set(accepted)[1]
    restores = [item for item in attestations if item.predicate == "effect:accepted-restore"]
    assert len(restores) == 1
    effects = [
        item
        for item in attestations
        if item.predicate == "effect:git-ref-update" and item.plan_digest == restores[0].plan_digest
    ]
    assert len(effects) == 1


def test_restore_reports_a_concurrent_restore_as_in_progress(tmp_path):
    accepted, good, bad = restore_fixture(tmp_path)
    lock = local_state_root(accepted) / "accepted-restore.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(lock), mode=0o600):
        waiting = restore_accepted(root=accepted, expect_head=bad, apply=True, authorized=True)
    assert waiting["verdict"] == "block"
    assert waiting["state"] == "waiting"
    assert waiting["required_gaps"] == ["accepted_restore_in_progress"]
    assert git(accepted, "rev-parse", "dev") == bad
    assert good != bad


def test_restore_coordinates_refuse_a_ref_that_moved_after_preview(tmp_path):
    accepted, good, bad = restore_fixture(tmp_path)
    coordinates = restore_accepted(root=accepted, expect_head=bad)["coordinates"]
    moved = commit_fixture_file(accepted, "notes/moved.txt", "moved\n", "wip: moved again")
    assert moved not in {good, bad}

    with pytest.raises(ValueError, match="accepted_restore_ref_drift"):
        validate_restore_coordinates(accepted, coordinates, process_actor())


def test_restore_record_validation_refuses_tampered_evidence_and_plans(tmp_path):
    accepted, _good, bad = restore_fixture(tmp_path)
    coordinates = restore_accepted(root=accepted, expect_head=bad)["coordinates"]
    plan = restore_plan(accepted, coordinates)
    record = restore_record(coordinates, plan)

    def with_body(**changes: Any) -> Any:
        payload = record.payload.model_copy(update={"body": {**record.payload.body, **changes}})
        return record.model_copy(update={"payload": payload})

    tampered_coordinates = with_body(coordinates={"old": bad})
    with pytest.raises(ValueError, match="accepted_restore_evidence_invalid"):
        restore_record_coordinates(tampered_coordinates)

    tampered_plan = with_body(plan_digest="0" * 64)
    with pytest.raises(ValueError, match="accepted_restore_plan_mismatch"):
        validate_restore_result(accepted, tampered_plan, process_actor())
