"""Return an archive whose proof failed to its exact pre-archive head."""

from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

import ethos.adapters.mutation.lane_lifecycle.archive.command as archive
import ethos.adapters.mutation.lane_lifecycle.archive.compensation as compensation
from ethos.adapters.repo.attestation_set import record_attestations
from ethos.adapters.repo.git_effect_attestation import recover_plan
from ethos.contracts.outcome import refusal
from tests.support.ethos_cli_runner import run_ethos
from tests.support.governed_repository import git
from tests.support.openspec_lifecycle import completed_lifecycle
from tests.support.semantic import attestation_fixture

if TYPE_CHECKING:
    from pathlib import Path

    from ethos.contracts.semantic import Attestation
    from tests.support.openspec_lifecycle import OpenSpecLifecycle

_PROPOSAL = "refs/heads/proposal/fixture-change"


def _compensate(lifecycle: OpenSpecLifecycle, expect_head: str) -> dict[str, object]:
    return archive.archive_change(
        root=lifecycle.worktree,
        change="fixture-change",
        expect_head=expect_head,
        apply=True,
        compensate=True,
    )


def _publication(desired: str, *, hour: int) -> Attestation:
    """Record what the executor records when it publishes or retires the proposal on one peer."""
    update = {"expected": "0" * 40, "desired": desired, "target_ref": _PROPOSAL}
    return attestation_fixture(
        predicate="publication:remote-effect",
        verifier="ethos:remote-publication-executor",
        subject=f"git:commit:{desired}",
        issued_at=datetime(2026, 10, 31, hour, tzinfo=UTC),
        payload_kind="publication:remote-effect",
        payload_body={"plan": {"effect": {"targets": [{"id": "github", "updates": [update]}]}}},
        evidence_refs=(f"git:github:{_PROPOSAL}:{desired}",),
    )


def test_an_archive_returns_to_its_pre_archive_head(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lifecycle = completed_lifecycle(tmp_path, monkeypatch)
    source = lifecycle.head
    archived = str(lifecycle.archive()["head"])
    command = ("lane", "archive-change", "--change", "fixture-change", "--expect-head", archived)

    preview = run_ethos(*command, "--compensate", "--json", cwd=lifecycle.worktree)["data"]
    assert (preview["state"], preview["previous_head"]) == ("ready_to_compensate", source)
    assert lifecycle.head == archived

    applied = run_ethos(*command, "--compensate", "--apply", "--json", cwd=lifecycle.worktree)
    assert (applied["data"]["state"], applied["data"]["compensation_state"]) == (
        "compensated",
        "completed",
    )
    assert lifecycle.head == source
    assert lifecycle.active.is_dir()
    assert not git(lifecycle.worktree, "status", "--short")
    ref = f"refs/heads/{lifecycle.branch}"
    operation = "openspec.archive.compensate"
    assert recover_plan(lifecycle.worktree, operation=operation, desired=source, ref_name=ref)
    assert lifecycle.archive()["head"] != source


@pytest.mark.parametrize("fault", ["unarchived", "landed", "head", "dirty", "actor"])
def test_compensation_refuses_an_inexact_archive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fault: str
) -> None:
    lifecycle = completed_lifecycle(tmp_path, monkeypatch)
    head = lifecycle.head if fault == "unarchived" else str(lifecycle.archive()["head"])
    gap = {
        "unarchived": "openspec_archive_compensation_unavailable:fixture-change",
        "landed": "openspec_archive_landed:fixture-change",
        "head": "expect_head_mismatch",
        "dirty": "work_lane_dirty",
        "actor": f"lease_holder_mismatch:{lifecycle.branch}",
    }[fault]
    if fault == "landed":
        candidate = git(lifecycle.candidate, "branch", "--show-current")
        git(lifecycle.candidate, "merge", "--ff-only", head)
        assert git(lifecycle.candidate, "rev-parse", candidate) == head
    if fault == "dirty":
        (lifecycle.worktree / "untracked.md").write_text("Unrelated work.\n", encoding="utf-8")
    if fault == "actor":
        monkeypatch.setenv("ETHOS_ACTOR", "agent:test:case:other")
    observe = ("show-ref",), ("status", "--porcelain")
    before = [git(lifecycle.worktree, *args) for args in observe]

    report = _compensate(lifecycle, "f" * 40 if fault == "head" else head)

    assert (report["state"], report["required_gaps"]) == ("blocked", [gap])
    assert report["effect_state"] == "zero_effect"
    assert [git(lifecycle.worktree, *args) for args in observe] == before


def test_a_published_archive_waits_for_its_proposal_retirement(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A proposal that selects the archived head is retired first, while the lane retains it."""
    lifecycle = completed_lifecycle(tmp_path, monkeypatch)
    source = lifecycle.head
    archived = str(lifecycle.archive()["head"])
    record_attestations(lifecycle.worktree, (_publication(archived, hour=1),))

    refused = _compensate(lifecycle, archived)

    assert (refused["state"], refused["required_gaps"], refused["effect_state"]) == (
        "blocked",
        ["openspec_archive_published:fixture-change"],
        "zero_effect",
    )
    assert refused["next_action"] == (
        f"ethos publish --retire --ref {_PROPOSAL} --probe-remote --expect-head {archived} --json"
    )
    assert lifecycle.head == archived
    record_attestations(lifecycle.worktree, (_publication("0" * 40, hour=2),))
    assert (_compensate(lifecycle, archived)["state"], lifecycle.head) == ("compensated", source)


def test_a_registered_refusal_raised_as_type_error_is_reported_not_raised(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`commit_policy_invalid:must_be_table` arrives as `TypeError`; it is still a refusal."""
    lifecycle = completed_lifecycle(tmp_path, monkeypatch)
    head = lifecycle.head
    monkeypatch.setattr(
        archive,
        "load_commit_policy",
        Mock(side_effect=TypeError("commit_policy_invalid:must_be_table")),
    )

    report = archive.archive_change(
        root=lifecycle.worktree, change="fixture-change", expect_head=head
    )

    assert report["required_gaps"] == ["commit_policy_invalid:must_be_table"]
    assert (report["state"], report["effect_state"]) == ("repair_required", "zero_effect")
    assert lifecycle.head == head


def test_an_unregistered_type_error_escapes_as_the_defect_it_is(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lifecycle = completed_lifecycle(tmp_path, monkeypatch)
    monkeypatch.setattr(archive, "load_commit_policy", Mock(side_effect=TypeError("boom")))

    with pytest.raises(TypeError, match="boom"):
        archive.archive_change(
            root=lifecycle.worktree, change="fixture-change", expect_head=lifecycle.head
        )


def test_a_type_error_whose_prose_starts_with_a_family_prefix_is_raised(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A signature error names a registered prefix but is not a code; it must escape."""
    lifecycle = completed_lifecycle(tmp_path, monkeypatch)
    message = "openspec_base_command() takes 0 positional arguments but 1 was given"
    monkeypatch.setattr(archive, "load_commit_policy", Mock(side_effect=TypeError(message)))

    with pytest.raises(TypeError, match="positional arguments"):
        archive.archive_change(
            root=lifecycle.worktree, change="fixture-change", expect_head=lifecycle.head
        )


def test_an_unregistered_value_error_escapes_as_the_defect_it_is(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A `ValueError("<prose>")` is a defect, not a refusal; it must not become a report."""
    lifecycle = completed_lifecycle(tmp_path, monkeypatch)
    message = "fatal: Unable to create '.git/index.lock': File exists."
    monkeypatch.setattr(archive, "load_commit_policy", Mock(side_effect=ValueError(message)))

    with pytest.raises(ValueError, match=r"index\.lock"):
        archive.archive_change(
            root=lifecycle.worktree, change="fixture-change", expect_head=lifecycle.head
        )


def test_a_git_effect_refusal_still_reports_its_registered_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`git_effects` raises a registered refusal; the archive reports its code, never raises it."""
    lifecycle = completed_lifecycle(tmp_path, monkeypatch)
    monkeypatch.setattr(
        archive,
        "load_commit_policy",
        Mock(side_effect=refusal("git_effect_compensation_failed")),
    )

    report = archive.archive_change(
        root=lifecycle.worktree, change="fixture-change", expect_head=lifecycle.head
    )

    assert report["required_gaps"] == ["git_effect_compensation_failed"]


def test_an_interrupted_compensation_finishes_its_restore(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lifecycle = completed_lifecycle(tmp_path, monkeypatch)
    source = lifecycle.head
    archived = str(lifecycle.archive()["head"])
    with monkeypatch.context() as interrupted:
        interrupted.setattr(
            compensation, "compensate_git_worktree", Mock(side_effect=OSError("interrupted"))
        )
        stopped = _compensate(lifecycle, archived)
    assert (stopped["state"], stopped["effect_state"]) == ("repair_required", "committed")
    # An operating-system failure is named under its registered code, not by its message.
    assert stopped["required_gaps"] == ["archive_operation_io_failed"]
    assert stopped["next_action"] == (
        f"ethos lane archive-change --change fixture-change --expect-head {archived} "
        "--compensate --apply --json"
    )
    assert lifecycle.head == source
    assert git(lifecycle.worktree, "status", "--short")

    resumed = _compensate(lifecycle, archived)

    assert (resumed["state"], resumed["head"]) == ("compensated", source)
    assert lifecycle.active.is_dir()
    assert not git(lifecycle.worktree, "status", "--short")
