"""Expose handoff context, lease and holder failures without losing their causes."""

import sqlite3
from contextlib import nullcontext
from typing import TYPE_CHECKING
from typing import Any

import pytest

import ethos.adapters.mutation.lane_lifecycle.handoff.destination_import as destination_import
import ethos.adapters.mutation.lane_lifecycle.handoff.transfer as transfer
import ethos.adapters.repo.git_effects as git_effects
from ethos.adapters.store.state.lease.projection import LeaseObservation
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.contracts.coordination import CrossHostHandoffExportRequest
from ethos.contracts.coordination import CrossHostHandoffImportRequest
from ethos.contracts.outcome import refuse
from ethos.contracts.outcome import refused_gaps
from tests.support.governed_repository import git
from tests.support.governed_repository import start_adopted_candidate
from tests.support.lifecycle_cases import bound_observation
from tests.support.lifecycle_cases import observe_session

if TYPE_CHECKING:
    from pathlib import Path
    from subprocess import CompletedProcess


@pytest.mark.parametrize(
    ("text", "file_content", "gap"),
    [
        ("inline", "file", "handoff_context_ambiguous"),
        ("", "", "handoff_context_required"),
        ("", None, "handoff_context_file_unreadable"),
    ],
)
def test_handoff_context_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str, file_content: str | None, gap: str
) -> None:
    context_file = tmp_path / "context.md"
    if file_content is not None:
        context_file.write_text(file_content, encoding="utf-8")

    request = _export_request(
        tmp_path, root=tmp_path.as_posix(), context_text=text, context_file=context_file.as_posix()
    )
    _mock_export_observations(monkeypatch, tmp_path)

    report = transfer.export_cross_host_handoff(request)

    assert gap in report["required_gaps"]


@pytest.mark.parametrize(
    ("lease", "gap"),
    [
        ({"lease_state": "unknown"}, "work_lane_lease_unknown:work/example"),
        ({"lease_state": "expired"}, "work_lane_lease_expired:work/example"),
        ({}, "work_lane_missing_lease:work/example"),
    ],
)
def test_lease_state_gap_is_actionable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, lease: dict[str, object], gap: str
) -> None:
    _mock_export_observations(monkeypatch, tmp_path, lease=lease)

    report = transfer.export_cross_host_handoff(_export_request(tmp_path))

    assert gap in report["required_gaps"]


def test_import_reports_invalid_holder_before_effects(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    package = tmp_path / "package"
    package.mkdir()
    _verified_package(monkeypatch, tmp_path)
    monkeypatch.setattr(
        transfer, "apply_handoff_import", lambda **_kwargs: pytest.fail("effect must not run")
    )

    report = transfer.import_cross_host_handoff(
        CrossHostHandoffImportRequest(
            root=tmp_path.as_posix(),
            package=package.as_posix(),
            target_holder_ref="invalid",
            apply=True,
        )
    )

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [
        "target_holder_ref_invalid",
        "handoff_target_holder_mismatch",
        "lease_holder_mismatch:work/example",
    ]


@pytest.mark.parametrize(
    ("gaps", "expected"),
    [
        (("destination_cas_stale",), ["handoff_import_failed:destination_cas_stale"]),
        (
            ("import_ref_failed", "handoff_import_compensation_failed"),
            ["handoff_import_failed:import_ref_failed", "handoff_import_compensation_failed"],
        ),
    ],
)
def test_import_wraps_effect_failure_in_public_gap(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    gaps: tuple[str, ...],
    expected: list[str],
) -> None:
    """The effect's leading failure is named as the import's; what its refusal adds follows."""
    holder = "agent:test:case:target"
    package = tmp_path / "package"
    package.mkdir()
    monkeypatch.setenv("ETHOS_ACTOR", holder)
    _verified_package(monkeypatch, tmp_path, holder)

    def fail_import(**_kwargs):
        refuse(*gaps)

    monkeypatch.setattr(transfer, "apply_handoff_import", fail_import)

    report = transfer.import_cross_host_handoff(
        CrossHostHandoffImportRequest(
            root=tmp_path.as_posix(),
            package=package.as_posix(),
            target_holder_ref=holder,
            apply=True,
        )
    )

    assert report["verdict"] == "block"
    assert report["state"] == "blocked"
    assert report["required_gaps"] == expected
    assert report["mutation"]["decision"]["verdict"] == "block"


def _unknown_lease(_database: Path, branch: str) -> LeaseObservation:
    return LeaseObservation("unknown", branch)


def _foreign_bound_lease(_database: Path, branch: str) -> LeaseObservation:
    """Return the target's Lease bound to another session, as the store projects it."""
    return bound_observation(branch=branch, holder="agent:claude:session:mine", session_id="other")


@pytest.mark.parametrize("apply", [False, True])
@pytest.mark.parametrize(
    ("observe", "gap"),
    [
        (_foreign_bound_lease, "lease_binding_mismatch:work/example"),
        (_unknown_lease, "handoff_import_lease_unknown"),
        (None, "handoff_import_lease_unknown"),
    ],
)
def test_an_import_names_the_destination_lease_it_cannot_resume(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, observe: object, gap: str, *, apply: bool
) -> None:
    """A preview, and an apply request before its effect, refuse a Lease the import cannot use."""
    holder = "agent:claude:session:mine"
    package = tmp_path / "package"
    package.mkdir()
    monkeypatch.setenv("ETHOS_ACTOR", holder)
    observe_session(monkeypatch, "mine")
    _verified_package(monkeypatch, tmp_path, holder)
    if observe is None:
        # The store's real reader meets a state file that is not a database.
        (tmp_path / "state.sqlite").write_bytes(b"not a database")
        observe = observe_lease
    monkeypatch.setattr(destination_import, "observe_lease", observe)
    monkeypatch.setattr(
        transfer, "apply_handoff_import", lambda **_kwargs: pytest.fail("effect must not run")
    )

    report = transfer.import_cross_host_handoff(
        CrossHostHandoffImportRequest(
            root=tmp_path.as_posix(),
            package=package.as_posix(),
            target_holder_ref=holder,
            apply=apply,
        )
    )

    assert report["verdict"] == "block"
    assert report["required_gaps"] == [gap]


@pytest.mark.parametrize(
    ("observe", "gap"),
    [
        (None, "handoff_import_lease_unknown"),
        (_foreign_bound_lease, "lease_binding_mismatch:work/example"),
    ],
)
def test_the_apply_refuses_a_destination_lease_with_the_preview_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, observe: object, gap: str
) -> None:
    """The apply's own read refuses what the preview refuses, with its code, before any effect.

    The public report frames that refusal as the import's failure, since it came from the effect.
    """
    store = tmp_path / "s.sqlite"
    store.write_bytes(b"not a database")
    monkeypatch.setenv("ETHOS_ACTOR", "agent:claude:session:mine")
    observe_session(monkeypatch, "mine")
    monkeypatch.setattr(destination_import, "state_database", lambda _root: store)
    if observe is not None:
        monkeypatch.setattr(destination_import, "observe_lease", observe)
    monkeypatch.setattr(
        destination_import, "import_objects", lambda *_a: pytest.fail("effect must not run")
    )
    manifest = {"source_lane_ref": "work/example", "source_head": "a" * 40}

    with pytest.raises(ValueError, match=rf"^{gap}$"):
        destination_import.apply_handoff_import(
            destination=tmp_path,
            package=tmp_path / "package",
            manifest=manifest,
            target_holder_ref="agent:claude:session:mine",
        )


def test_a_failed_import_whose_lease_cannot_be_read_keeps_its_own_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Compensation reads the Lease as the apply does; one it cannot read is left and named.

    The import's own failure leads the refusal, and the unread Lease follows it.
    """
    reads = iter([LeaseObservation("missing", "work/example"), None])

    def observe(_database: Path, _branch: str) -> LeaseObservation:
        observed = next(reads)
        if observed is None:
            message = "file is not a database"
            raise sqlite3.DatabaseError(message)
        return observed

    def fail_acquire(*_args: object) -> tuple[dict[str, object], bool]:
        message = "import_acquire_failed"
        raise ValueError(message)

    monkeypatch.setattr(destination_import, "state_database", lambda _root: tmp_path / "s.sqlite")
    monkeypatch.setattr(destination_import, "observe_lease", observe)
    monkeypatch.setattr(destination_import, "import_objects", lambda *_a: nullcontext((None, None)))
    monkeypatch.setattr(destination_import, "_acquire_or_recover_lease", fail_acquire)
    monkeypatch.setattr(
        destination_import,
        "compensate_failed_import",
        lambda **_kwargs: pytest.fail("an unread Lease is not compensated"),
    )
    manifest = {"source_lane_ref": "work/example", "source_head": "a" * 40}

    with pytest.raises(ValueError, match=r"^import_acquire_failed$") as raised:
        destination_import.apply_handoff_import(
            destination=tmp_path,
            package=tmp_path / "package",
            manifest=manifest,
            target_holder_ref="agent:claude:session:mine",
        )
    assert refused_gaps(raised.value) == ("import_acquire_failed", "handoff_import_lease_unknown")


def test_a_failed_compensation_follows_the_import_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The import's own failure leads its refusal; the compensation that failed follows it.

    The mint and the ref step run on an adopted repository; Git refuses the ref update through
    the public seam, and only the compensation is replaced.
    """
    destination, _candidate = start_adopted_candidate(tmp_path / "repo")
    holder = "agent:claude:session:mine"
    observe_session(monkeypatch, "mine")
    monkeypatch.setenv("ETHOS_ACTOR", holder)
    real_run_git = destination_import.run_git

    def refuse_ref_update(root: Path, *args: str, **kwargs: Any) -> CompletedProcess[Any]:
        if args[:2] == ("update-ref", "--stdin"):
            message = "import_ref_failed"
            raise ValueError(message)
        return real_run_git(root, *args, **kwargs)

    def fail_compensation(**kwargs: object) -> None:
        lease = kwargs["lease"]
        assert isinstance(lease, dict)
        assert lease["generation"] == 1
        message = "handoff_import_compensation_failed"
        raise ValueError(message)

    monkeypatch.setattr(destination_import, "import_objects", lambda *_a: nullcontext(({}, [])))
    monkeypatch.setattr(destination_import, "run_git", refuse_ref_update)
    monkeypatch.setattr(git_effects, "run_git", refuse_ref_update)
    monkeypatch.setattr(destination_import, "compensate_failed_import", fail_compensation)
    manifest = {
        "source_lane_ref": "work/example",
        "source_head": git(destination, "rev-parse", "HEAD"),
    }

    with pytest.raises(ValueError, match=r"^import_ref_failed$") as raised:
        destination_import.apply_handoff_import(
            destination=destination,
            package=tmp_path / "package",
            manifest=manifest,
            target_holder_ref=holder,
        )
    assert refused_gaps(raised.value) == ("import_ref_failed", "handoff_import_compensation_failed")


def test_export_reports_each_invalid_holder_identity(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _mock_export_observations(monkeypatch, tmp_path)

    report = transfer.export_cross_host_handoff(
        _export_request(tmp_path, holder_ref="invalid", target_holder_ref="also-invalid")
    )

    assert "holder_ref_invalid" in report["required_gaps"]
    assert "target_holder_ref_invalid" in report["required_gaps"]


def _export_request(tmp_path: Path, **overrides: object) -> CrossHostHandoffExportRequest:
    values: dict[str, object] = {
        "root": tmp_path.as_posix(),
        "branch": "work/example",
        "holder_ref": "agent:test:case:source",
        "target_holder_ref": "agent:test:case:target",
        "generation": 1,
        "expires_at": "2026-08-29T12:00:00+00:00",
        "expect_head": "b" * 40,
        "context_text": "context",
        "context_file": None,
        "apply": False,
    }
    return CrossHostHandoffExportRequest(**(values | overrides))


def _mock_export_observations(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, *, lease: dict[str, object] | None = None
) -> None:
    observed_lease = {
        "lease_state": "valid",
        "holder_ref": "agent:test:case:source",
        "generation": 1,
        "expires_at": "2026-08-29T12:00:00+00:00",
    }
    if lease is not None:
        observed_lease = lease
    monkeypatch.setenv("ETHOS_ACTOR", "agent:test:case:source")
    monkeypatch.setattr(transfer, "repository_root", lambda _root: tmp_path)
    monkeypatch.setattr(
        transfer, "workspace_status", lambda _root: {"role": "work_lane", "branch": "work/example"}
    )
    monkeypatch.setattr(
        transfer,
        "git_stdout_checked",
        lambda _root, *args: "b" * 40 if args[-1] == "HEAD" else "c" * 40,
    )
    monkeypatch.setattr(
        transfer, "leases_by_branch", lambda _root: {"work/example": observed_lease}
    )
    monkeypatch.setattr(transfer, "changed_paths", lambda _root: ())
    monkeypatch.setattr(transfer.handoff_package, "dirty_content_sha256", lambda _root: "f" * 64)


def _verified_package(
    monkeypatch: pytest.MonkeyPatch, root: Path, holder: str = "agent:test:case:target"
) -> None:
    """Resolve `root` as a clean accepted root whose package verifies for `holder`."""
    manifest = {
        "package_id": "handoff:1",
        "source_lane_ref": "work/example",
        "source_head": "a" * 40,
        "source_tree": "b" * 40,
        "target_holder_ref": holder,
    }
    monkeypatch.setattr(transfer, "repository_root", lambda _root: root)
    monkeypatch.setattr(
        transfer, "workspace_status", lambda _root: {"role": "accepted_root", "dirty": False}
    )
    monkeypatch.setattr(
        transfer.handoff_package, "verified_handoff_manifest", lambda **_kwargs: (manifest, [])
    )
    # The destination holds no Lease for the lane yet, as a first import finds it.
    monkeypatch.setattr(destination_import, "state_database", lambda _root: root / "state.sqlite")
    monkeypatch.setattr(
        destination_import,
        "observe_lease",
        lambda _database, branch: LeaseObservation("missing", branch),
    )
