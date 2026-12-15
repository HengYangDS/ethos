"""The exact four-coordinate CAS: stale coordinates, conflicts and fail-closed reads."""

import sqlite3
from contextlib import closing
from datetime import UTC
from datetime import datetime
from datetime import timedelta

import pytest

import ethos.adapters.store.state.lease.lifecycle.transitions as lease_storage
import ethos.adapters.store.state.lease.projection as lease_projection
from ethos.adapters.store.state.lease.lifecycle.effects import revoke_lease
from ethos.adapters.store.state.schema import initialize_state_connection
from tests.support.governed_repository import SOURCE_HOLDER
from tests.support.lifecycle_cases import CASE_TARGET as TARGET
from tests.support.lifecycle_cases import case_takeover
from tests.support.lifecycle_cases import operation_request
from tests.support.lifecycle_cases import strict_lease

SOURCE = SOURCE_HOLDER


@pytest.mark.parametrize(
    ("field", "value"),
    [("holder_ref", TARGET), ("generation", 2), ("expires_at", "2026-08-29T00:00:00+00:00")],
)
@pytest.mark.parametrize("effect", [lease_storage.apply_lease_operation, revoke_lease])
def test_stale_coordinate_rejects_without_mutation(
    tmp_path, field: str, value: object, effect
) -> None:
    database = tmp_path / "state.sqlite"
    acquired = lease_storage.acquire_lease(database, lease=strict_lease(holder=SOURCE))

    with pytest.raises(ValueError, match="lease_generation_stale:work/example"):
        effect(database, request=operation_request(acquired).model_copy(update={field: value}))

    assert lease_projection.observe_lease(database, "work/example").record() == acquired


def test_storage_rejects_conflicting_nonapplying_or_unknown_operations(tmp_path) -> None:
    database = tmp_path / "state.sqlite"
    lease = strict_lease(holder=SOURCE)
    acquired = lease_storage.acquire_lease(database, lease=lease)
    with pytest.raises(ValueError, match="lane_lease_conflict:work/example"):
        lease_storage.acquire_lease(database, lease=lease)

    for request, gap in (
        (operation_request(acquired, "unknown"), "lease_operation_unknown:unknown"),
        (operation_request(acquired, "resume"), "lease_not_expired:work/example"),
        (
            operation_request(acquired).model_copy(update={"apply": False}),
            "lease_apply_required:renew",
        ),
    ):
        with pytest.raises(ValueError, match=gap):
            lease_storage.apply_lease_operation(database, request=request)
    with pytest.raises(ValueError, match="lease_apply_required:takeover"):
        lease_storage.takeover_lease(database, request=case_takeover(acquired, apply=False))
    assert lease_projection.observe_lease(database, "work/example").record() == acquired


def test_storage_observation_and_exact_cas_fail_closed(tmp_path) -> None:
    lease = strict_lease(holder=SOURCE)
    request = operation_request(lease.to_payload())
    assert (
        lease_projection.observe_lease(tmp_path / "missing.sqlite", "work/missing").state
        == "missing"
    )
    assert lease_projection.lease_observations(tmp_path / "missing.sqlite") == []
    with pytest.raises(ValueError, match="work_lane_missing_lease:work/example"):
        lease_storage.apply_lease_operation(tmp_path / "missing.sqlite", request=request)

    unknown = tmp_path / "unknown.sqlite"
    with closing(sqlite3.connect(unknown)) as connection, connection:
        assert lease_projection.observe_lease(unknown, "work/example").record() == {
            "subject": "work/example",
            "lease_state": "missing",
        }
        assert lease_projection.lease_rows(unknown) == []
        connection.execute("begin immediate")
        initialize_state_connection(connection)
        connection.execute(
            "insert into leases(lane_ref, holder_ref, generation, expires_at) values (?, ?, ?, ?)",
            ("work/example", SOURCE, 1, "not-a-time"),
        )
    assert lease_projection.observe_lease(unknown, "work/example").state == "unknown"
    assert lease_projection.observe_lease(unknown, "work/example").record()["error"]
    with pytest.raises(ValueError, match="lease_unknown:work/example"):
        lease_projection.lease_record(("work/example", SOURCE, 1, "not-a-time"))
    with pytest.raises(ValueError, match="lease_unknown:work/example"):
        lease_storage.apply_lease_operation(
            unknown, request=request.model_copy(update={"expires_at": "not-a-time"})
        )

    expired = tmp_path / "expired.sqlite"
    expired_record = lease_storage.acquire_lease(
        expired,
        lease=strict_lease(holder=SOURCE, expires_at=datetime.now(UTC) - timedelta(seconds=1)),
    )
    with pytest.raises(ValueError, match="lease_expired:work/example"):
        lease_storage.apply_lease_operation(expired, request=operation_request(expired_record))
    resumed = lease_storage.apply_lease_operation(
        expired, request=operation_request(expired_record, "resume")
    )
    assert (resumed["generation"], resumed["holder_ref"]) == (2, SOURCE)

    now = datetime.now(UTC)
    for branch, expires in (("valid", now + timedelta(days=1)), ("expired", now)):
        lease_storage.acquire_lease(
            unknown, lease=strict_lease(branch=f"work/{branch}", expires_at=expires)
        )
    observations = lease_projection.lease_observations(unknown, observed_at=now)
    assert [(item.subject, item.state) for item in observations] == [
        ("work/example", "unknown"),
        ("work/expired", "expired"),
        ("work/valid", "valid"),
    ]

    database = tmp_path / "cas.sqlite"
    lease_storage.acquire_lease(database, lease=lease)
    current = lease_projection.observe_lease(database, "work/example").row
    assert current is not None
    with closing(sqlite3.connect(database)) as connection, connection:
        read = lease_projection.observe_lease_from_connection
        before = read(connection, "work/example").record()
        with pytest.raises(ValueError, match="lease_reissue_identity_mismatch:work/example"):
            lease_storage.replace_exact_lease_from_connection(
                connection,
                current=current,
                replacement=strict_lease(branch="work/other", holder=SOURCE),
            )
        # Read back inside the same transaction: a refusal that had written first would commit
        # on this block's exit, and a separate reader would not see the pending write.
        assert read(connection, "work/example").record() == before
        connection.execute("delete from leases where lane_ref = ?", ("work/example",))
        with pytest.raises(ValueError, match="lease_generation_stale:work/example"):
            lease_storage.replace_exact_lease_from_connection(
                connection, current=current, replacement=strict_lease(holder=SOURCE, generation=2)
            )


def test_a_generation_that_is_not_an_integer_reads_unknown() -> None:
    """A stored generation no writer minted leaves the Lease unreadable, not valid at zero."""
    lease = strict_lease(holder=SOURCE)
    row = (
        lease.lane_ref,
        lease.holder_ref.serialize(),
        "not-a-generation",
        lease.expires_at.isoformat(),
        None,
    )
    observation = lease_projection.observe_lease_row(row)
    assert observation.state == "unknown"
    assert observation.error.startswith("lease_generation_unreadable:")
