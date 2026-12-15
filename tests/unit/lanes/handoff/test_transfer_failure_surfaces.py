"""Expose handoff context, lease and holder failures without losing their causes."""

import sqlite3
import subprocess
from contextlib import contextmanager
from contextlib import nullcontext
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from types import SimpleNamespace
from typing import TYPE_CHECKING
from typing import Any

import pytest

import ethos.adapters.mutation.lane_lifecycle.handoff.destination_cleanup as destination_cleanup
import ethos.adapters.mutation.lane_lifecycle.handoff.destination_import as destination_import
import ethos.adapters.mutation.lane_lifecycle.handoff.transfer as transfer
import ethos.adapters.repo.git_effects as git_effects
import ethos.adapters.store.state.lease.projection as lease_projection
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.adapters.store.state.lease.lifecycle.transitions import acquire_lease
from ethos.adapters.store.state.lease.projection import LeaseObservation
from ethos.adapters.store.state.lease.projection import observe_lease
from ethos.contracts.coordination import CrossHostHandoffExportRequest
from ethos.contracts.coordination import CrossHostHandoffImportRequest
from ethos.contracts.coordination import HolderRef
from ethos.contracts.coordination import LaneLease
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.outcome import refuse
from ethos.contracts.outcome import refused_gaps
from tests.support.governed_repository import SOURCE_HOLDER
from tests.support.governed_repository import git
from tests.support.governed_repository import start_adopted_candidate
from tests.support.lifecycle_cases import bound_observation
from tests.support.lifecycle_cases import observe_session

if TYPE_CHECKING:
    from pathlib import Path
    from subprocess import CompletedProcess

# The session the identity tests here observe as their own, and its holder ref.
SESSION = "mine"
MINE = f"agent:claude:session:{SESSION}"


@pytest.mark.parametrize(
    ("text", "file_content", "gap"),
    [
        ("inline", "file", "handoff_context_ambiguous"),
        ("", "", "handoff_context_required"),
        ("", None, "handoff_context_file_unreadable"),
    ],
)
def test_handoff_context_fails_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    text: str,
    file_content: str | None,
    gap: str,
) -> None:
    context_file = tmp_path / "context.md"
    if file_content is not None:
        context_file.write_text(file_content, encoding="utf-8")

    request = _export_request(
        tmp_path,
        root=tmp_path.as_posix(),
        context_text=text,
        context_file=context_file.as_posix(),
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
        transfer,
        "apply_handoff_import",
        lambda **_kwargs: pytest.fail("effect must not run"),
    )

    report = _import(tmp_path, "invalid", apply=True)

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
            [
                "handoff_import_failed:import_ref_failed",
                "handoff_import_compensation_failed",
            ],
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

    report = _import(tmp_path, holder, apply=True)

    assert report["verdict"] == "block"
    assert report["state"] == "blocked"
    assert report["required_gaps"] == expected
    assert report["mutation"]["decision"]["verdict"] == "block"


def test_an_unconfirmed_import_commit_reads_unknown(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    """An import whose Lease commit cannot be confirmed is unknown, not a known refusal.

    The destination transaction itself runs; only its store commit is replaced, so the verdict
    is the one the import's own failure carries and the public report keeps it.
    """
    holder = "agent:test:case:target"
    package = tmp_path / "package"
    package.mkdir()
    monkeypatch.setenv("ETHOS_ACTOR", holder)
    _verified_package(monkeypatch, tmp_path, holder)

    def unconfirmed(*_args: object, **_kwargs: object) -> dict[str, object]:
        lane = "work/example"
        message = "disk I/O error"
        raise CommitUncertainError(lane, sqlite3.OperationalError(message))

    monkeypatch.setattr(destination_import, "import_objects", lambda *_a: nullcontext((None, None)))
    monkeypatch.setattr(
        destination_import,
        "run_git",
        lambda *_a, **_k: subprocess.CompletedProcess(args=(), returncode=1, stdout=b""),
    )
    monkeypatch.setattr(destination_import, "import_worktree_record", lambda *_a, **_k: None)
    monkeypatch.setattr(destination_import, "acquire_lease", unconfirmed)

    report = _import(tmp_path, holder, apply=True)

    assert (report["verdict"], report["state"]) == ("unknown", "blocked")
    assert report["required_gaps"] == ["handoff_import_failed:lease_commit_uncertain:work/example"]
    assert report["mutation"]["decision"]["verdict"] == "unknown"


def _unknown_lease(_database: Path, branch: str) -> LeaseObservation:
    return LeaseObservation("unknown", branch)


def _foreign_bound_lease(_database: Path, branch: str) -> LeaseObservation:
    """Return the target's Lease bound to another session, as the store projects it."""
    return bound_observation(branch=branch, holder=MINE, session_id="other")


def _migration_required_lease(_database: Path, _branch: str) -> LeaseObservation:
    """Raise what the store raises when its schema needs a migration this import cannot do."""
    message = "state_schema_migration_required"
    raise RuntimeError(message)


def _unnamed_store_error(_database: Path, _branch: str) -> LeaseObservation:
    """Raise a runtime failure the store does not name, which maps to no registered code."""
    message = "something the store did not name"
    raise RuntimeError(message)


@pytest.mark.parametrize("apply", [False, True])
@pytest.mark.parametrize(
    ("observe", "gap"),
    [
        (_foreign_bound_lease, "lease_binding_mismatch:work/example"),
        (_unknown_lease, "handoff_import_lease_unknown"),
        (_unnamed_store_error, "handoff_import_lease_unknown"),
        (_migration_required_lease, "state_schema_migration_required"),
        (None, "handoff_import_lease_unknown"),
    ],
)
def test_an_import_names_the_destination_lease_it_cannot_resume(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    observe: object,
    gap: str,
    *,
    apply: bool,
) -> None:
    """A preview, and an apply request before its effect, refuse a Lease the import cannot use."""
    holder = MINE
    package = tmp_path / "package"
    package.mkdir()
    monkeypatch.setenv("ETHOS_ACTOR", holder)
    observe_session(monkeypatch, SESSION)
    _verified_package(monkeypatch, tmp_path, holder)
    if observe is None:
        # The store's real reader meets a state file that is not a database.
        (tmp_path / "state.sqlite").write_bytes(b"not a database")
        observe = observe_lease
    monkeypatch.setattr(lease_projection, "observe_lease", observe)
    monkeypatch.setattr(
        transfer,
        "apply_handoff_import",
        lambda **_kwargs: pytest.fail("effect must not run"),
    )

    report = _import(tmp_path, holder, apply=apply)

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
    monkeypatch.setenv("ETHOS_ACTOR", MINE)
    observe_session(monkeypatch, SESSION)
    monkeypatch.setattr(destination_import, "state_database", lambda _root: store)
    if observe is not None:
        monkeypatch.setattr(lease_projection, "observe_lease", observe)
    monkeypatch.setattr(
        destination_import,
        "import_objects",
        lambda *_a: pytest.fail("effect must not run"),
    )
    with pytest.raises(ValueError, match=rf"^{gap}$"):
        _apply_import(tmp_path, tmp_path / "package")


def test_a_failed_import_whose_lease_cannot_be_read_keeps_its_own_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Compensation reads the Lease as the apply does; one it cannot read is left and named.

    The import's own failure leads the refusal, and the unread Lease follows it. Every step of
    the import is replaced here, so the surface's own merge of the two failures and the
    compensation guard it keeps are what this test proves; its sibling runs the real mint and
    the real ref step against an adopted repository.
    """
    reads = iter([LeaseObservation("missing", "work/example")] * 2 + [None])

    # The mint runs for real, so the caller is the target's own session and not a stranger.
    observe_session(monkeypatch, SESSION)
    monkeypatch.setenv("ETHOS_ACTOR", MINE)

    def observe(_database: Path, _branch: str) -> LeaseObservation:
        observed = next(reads)
        if observed is None:
            message = "file is not a database"
            raise sqlite3.DatabaseError(message)
        return observed

    def fail_acquire(*_args: object, **_kwargs: object) -> dict[str, object]:
        message = "import_acquire_failed"
        raise ValueError(message)

    monkeypatch.setattr(destination_import, "state_database", lambda _root: tmp_path / "s.sqlite")
    monkeypatch.setattr(lease_projection, "observe_lease", observe)
    monkeypatch.setattr(destination_import, "import_objects", lambda *_a: nullcontext((None, None)))
    monkeypatch.setattr(
        destination_import,
        "run_git",
        lambda *_a, **_k: subprocess.CompletedProcess(args=(), returncode=1, stdout=b""),
    )
    monkeypatch.setattr(destination_import, "import_worktree_record", lambda *_a, **_k: None)
    monkeypatch.setattr(destination_import, "acquire_lease", fail_acquire)
    monkeypatch.setattr(
        destination_import,
        "compensate_failed_import",
        lambda **_kwargs: pytest.fail("an unread Lease is not compensated"),
    )
    with pytest.raises(ValueError, match=r"^import_acquire_failed$") as raised:
        _apply_import(tmp_path, tmp_path / "package")
    assert refused_gaps(raised.value) == (
        "import_acquire_failed",
        "handoff_import_lease_unknown",
    )


def test_a_failed_compensation_follows_the_import_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The import's own failure leads its refusal; the compensation that failed follows it.

    The mint and the ref step run on an adopted repository; Git refuses the ref update where the
    effect runs it, and only the compensation is replaced. The compensation reports its own
    failure as one code, so that code is named beside the import's own gap.
    """
    destination, _candidate = start_adopted_candidate(tmp_path / "repo")
    holder = MINE
    observe_session(monkeypatch, SESSION)
    monkeypatch.setenv("ETHOS_ACTOR", holder)
    real_run_git = git_effects.run_git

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
    monkeypatch.setattr(git_effects, "run_git", refuse_ref_update)
    monkeypatch.setattr(destination_import, "compensate_failed_import", fail_compensation)
    with pytest.raises(ValueError, match=r"^import_ref_failed$") as failure:
        _apply_import(destination, tmp_path / "package", git(destination, "rev-parse", "HEAD"))
    assert refused_gaps(failure.value) == (
        "import_ref_failed",
        "handoff_import_compensation_failed",
    )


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
        "holder_ref": SOURCE_HOLDER,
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
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    *,
    lease: dict[str, object] | None = None,
) -> None:
    observed_lease = {
        "lease_state": "valid",
        "holder_ref": SOURCE_HOLDER,
        "generation": 1,
        "expires_at": "2026-08-29T12:00:00+00:00",
    }
    if lease is not None:
        observed_lease = lease
    monkeypatch.setenv("ETHOS_ACTOR", SOURCE_HOLDER)
    monkeypatch.setattr(transfer, "repository_root", lambda _root: tmp_path)
    monkeypatch.setattr(
        transfer,
        "workspace_status",
        lambda _root: {"role": "work_lane", "branch": "work/example"},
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
        transfer,
        "workspace_status",
        lambda _root: {"role": "accepted_root", "dirty": False},
    )
    monkeypatch.setattr(
        transfer.handoff_package,
        "verified_handoff_manifest",
        lambda **_kwargs: (manifest, []),
    )
    # The destination holds no Lease for the lane yet, as a first import finds it.
    monkeypatch.setattr(destination_import, "state_database", lambda _root: root / "state.sqlite")
    monkeypatch.setattr(
        lease_projection,
        "observe_lease",
        lambda _database, branch: LeaseObservation("missing", branch),
    )


def _import(root: Path, holder: str, *, apply: bool = True) -> dict[str, object]:
    """Import the package beside `root` for `holder` through the public command."""
    request = CrossHostHandoffImportRequest(
        root=root.as_posix(),
        package=(root / "package").as_posix(),
        target_holder_ref=holder,
        apply=apply,
    )
    return transfer.import_cross_host_handoff(request)


def test_a_failed_import_removes_its_carriers_between_two_short_lease_transactions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The carriers are removed while no write transaction is held; each Lease step holds one."""
    observed: list[str] = []
    depth = [0]
    (tmp_path / "state").mkdir()
    transaction = destination_cleanup.state_transaction

    @contextmanager
    def counted(database: Path, *, wal: bool = False):
        depth[0] += 1
        try:
            with transaction(database, wal=wal) as connection:
                yield connection
        finally:
            depth[0] -= 1

    monkeypatch.setattr(destination_cleanup, "state_transaction", counted)
    monkeypatch.setattr(
        destination_cleanup, "state_database", lambda _root: tmp_path / "state" / "state.db"
    )
    monkeypatch.setattr(
        destination_cleanup, "lease_binding", lambda *_args: SimpleNamespace(branch="work/example")
    )
    monkeypatch.setattr(
        destination_cleanup,
        "expected_current_lease",
        lambda *_args, **_kwargs: observed.append(f"lease:{depth[0]}"),
    )
    monkeypatch.setattr(
        destination_cleanup,
        "revoke_lease_from_connection",
        lambda *_args, **_kwargs: observed.append(f"revoke:{depth[0]}"),
    )
    monkeypatch.setattr(
        destination_cleanup,
        "remove_import_carriers",
        lambda *_args, **_kwargs: observed.append(f"carriers:{depth[0]}"),
    )
    destination_cleanup.compensate_failed_import(
        destination=tmp_path,
        manifest={"source_lane_ref": "work/example"},
        worktree_path=tmp_path / "worktree",
        lease={},
        object_environment={},
        run_git=lambda *_args, **_kwargs: None,
        verify_destination_identity=lambda *_args, **_kwargs: None,
    )
    assert observed == ["lease:1", "carriers:0", "lease:1", "revoke:1"]


def _minted_lease(database: Path) -> dict[str, Any]:
    """Mint the one Lease a failed import would have written into its destination."""
    return acquire_lease(
        database,
        lease=LaneLease(
            lane_ref="work/example",
            holder_ref=HolderRef.parse(MINE),
            generation=1,
            expires_at=datetime.now(UTC) + timedelta(days=1),
            holder_binding=None,
        ),
    )


def test_a_failed_import_revokes_the_lease_it_minted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Compensation removes the carriers and commits the revoke: the lane reads missing."""
    database = tmp_path / "state" / "state.db"
    lease = _minted_lease(database)
    removed: list[Path] = []
    monkeypatch.setattr(destination_cleanup, "state_database", lambda _root: database)
    monkeypatch.setattr(
        destination_cleanup,
        "remove_import_carriers",
        lambda *_args, **_kwargs: removed.append(tmp_path),
    )
    destination_cleanup.compensate_failed_import(
        destination=tmp_path,
        manifest={"source_lane_ref": "work/example"},
        worktree_path=tmp_path / "worktree",
        lease=lease,
        object_environment={},
        run_git=lambda *_args, **_kwargs: None,
        verify_destination_identity=lambda *_args, **_kwargs: None,
    )
    assert removed == [tmp_path]
    assert observe_lease(database, "work/example").state == "missing"


def test_a_lease_that_changes_during_the_removal_is_named_left_behind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A row that goes away between the two transactions is visible as the half-done state."""
    database = tmp_path / "state" / "state.db"
    lease = _minted_lease(database)

    def removal_revokes(*_args: object, **_kwargs: object) -> None:
        revoke_lease(
            database,
            request=LeaseOperationRequest(
                operation="revoke",
                branch="work/example",
                holder_ref=MINE,
                generation=1,
                expires_at=str(lease["expires_at"]),
                apply=True,
            ),
        )

    monkeypatch.setattr(destination_cleanup, "state_database", lambda _root: database)
    monkeypatch.setattr(destination_cleanup, "remove_import_carriers", removal_revokes)
    with pytest.raises(ValueError, match=r"^handoff_import_lease_left_behind$") as raised:
        destination_cleanup.compensate_failed_import(
            destination=tmp_path,
            manifest={"source_lane_ref": "work/example"},
            worktree_path=tmp_path / "worktree",
            lease=lease,
            object_environment={},
            run_git=lambda *_args, **_kwargs: None,
            verify_destination_identity=lambda *_args, **_kwargs: None,
        )
    assert raised.value.outcome.gaps == (
        "handoff_import_lease_left_behind",
        "work_lane_missing_lease:work/example",
    )


def _apply_import(destination: Path, package: Path, head: str = "a" * 40) -> None:
    """Apply the import of lane `work/example` at `head` for the holder ref `MINE`."""
    manifest = {"source_lane_ref": "work/example", "source_head": head}
    destination_import.apply_handoff_import(
        destination=destination,
        package=package,
        manifest=manifest,
        target_holder_ref=MINE,
    )
