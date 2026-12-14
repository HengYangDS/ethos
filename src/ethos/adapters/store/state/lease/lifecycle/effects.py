"""Exact Lane Lease identity and retirement effects."""

import sqlite3
from contextlib import closing
from typing import TYPE_CHECKING
from typing import Any

from ethos.adapters.store.state.lease.lifecycle.transitions import drop_bindings
from ethos.adapters.store.state.lease.lifecycle.transitions import expected_current_lease
from ethos.adapters.store.state.lease.lifecycle.transitions import record_binding
from ethos.adapters.store.state.lease.projection import lease_record
from ethos.adapters.store.state.lease.projection import observe_lease_from_connection

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from ethos.contracts.coordination import HolderBinding
    from ethos.contracts.coordination import LeaseOperationRequest


def migrate_lease(
    db_path: Path,
    *,
    request: LeaseOperationRequest,
    target: str,
    recheck: Callable[[], None],
) -> dict[str, Any]:
    """Move one exact live Lease relation after the attested Git rename, without reissuing it."""
    if request.operation != "rename" or not request.apply:
        message = "lease_apply_required:rename"
        raise ValueError(message)
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("pragma foreign_keys = on")
        connection.execute("begin immediate")
        row, lease = expected_current_lease(connection, request=request, require_expired=False)
        if row.holder_binding_json and lease.holder_binding is None:
            # A binding row this release cannot read is refused at the rename: moving it would
            # drop the row and leave the target plainly unbound, losing the refusal it earns.
            msg = f"lease_binding_unreadable:{row.lane_ref}"
            raise ValueError(msg)
        if observe_lease_from_connection(connection, target).state != "missing":
            msg = f"retained_topic_target_lease_present:{target}"
            raise ValueError(msg)
        recheck()
        cursor = connection.execute(
            "update leases set lane_ref = ?, generation = ? "
            "where lane_ref = ? and holder_ref = ? and generation = ? and expires_at = ?",
            (
                target,
                row.generation + 1,
                row.lane_ref,
                row.holder_ref,
                row.generation,
                row.expires_at,
            ),
        )
        if cursor.rowcount != 1:
            msg = f"lease_generation_stale:{row.lane_ref}"
            raise ValueError(msg)
        drop_bindings(connection, row.lane_ref)
        moved = lease.model_copy(update={"lane_ref": target, "generation": row.generation + 1})
        binding = record_binding(connection, moved, lease.holder_binding)
        recheck()
        connection.commit()
    return lease_record((target, row.holder_ref, row.generation + 1, row.expires_at, binding))


def rebind_lease(
    db_path: Path,
    *,
    request: LeaseOperationRequest,
    binding: HolderBinding | None,
) -> dict[str, Any]:
    """Record one process binding on an unbound exact generation.

    A generation that another rebind bound first is left as it is: the same session's binding is
    the no-op it asked for, and another session's is a race this rebind lost.
    """
    if request.operation != "rebind" or not request.apply:
        message = "lease_apply_required:rebind"
        raise ValueError(message)
    if binding is None:
        message = f"lease_binding_unavailable:{request.branch}"
        raise ValueError(message)
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("pragma foreign_keys = on")
        connection.execute("begin immediate")
        row, lease = expected_current_lease(connection, request=request, require_expired=None)
        if lease.holder_binding is not None:
            recorded = (lease.holder_binding.runtime, lease.holder_binding.session_id)
            if recorded != (binding.runtime, binding.session_id):
                message = f"lease_rebind_raced:{row.lane_ref}"
                raise ValueError(message)
            connection.commit()
            return lease_record(
                (
                    row.lane_ref,
                    row.holder_ref,
                    row.generation,
                    row.expires_at,
                    row.holder_binding_json,
                )
            )
        text = record_binding(connection, lease, binding)
        connection.commit()
    return lease_record((row.lane_ref, row.holder_ref, row.generation, row.expires_at, text))


def revoke_lease(
    db_path: Path,
    *,
    request: LeaseOperationRequest,
) -> dict[str, Any]:
    """Delete one exact local Lease generation."""
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("pragma foreign_keys = on")
        connection.execute("begin immediate")
        revoked = revoke_lease_from_connection(connection, request=request)
        connection.commit()
    return revoked


def revoke_lease_from_connection(
    connection: sqlite3.Connection,
    *,
    request: LeaseOperationRequest,
) -> dict[str, Any]:
    """Delete one request-bound Lease generation inside an active transaction."""
    row, _lease = expected_current_lease(
        connection,
        request=request,
        require_expired=None,
    )
    cursor = connection.execute(
        "delete from leases where lane_ref = ? and holder_ref = ? "
        "and generation = ? and expires_at = ?",
        (row.lane_ref, row.holder_ref, row.generation, row.expires_at),
    )
    if cursor.rowcount != 1:
        msg = f"lease_generation_stale:{row.lane_ref}"
        raise ValueError(msg)
    drop_bindings(connection, row.lane_ref)
    return {
        "revoked": True,
        "lane_ref": row.lane_ref,
        "holder_ref": row.holder_ref,
        "generation": row.generation,
        "expires_at": row.expires_at,
    }
