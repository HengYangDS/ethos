"""Exact four-coordinate SQLite Lane Lease transitions."""

import sqlite3
from contextlib import closing
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from typing import TYPE_CHECKING

from ethos.adapters.store.state.lease.projection import LeaseObservation
from ethos.adapters.store.state.lease.projection import LeaseRow
from ethos.adapters.store.state.lease.projection import binding_json
from ethos.adapters.store.state.lease.projection import lease_record
from ethos.adapters.store.state.lease.projection import observe_lease_from_connection
from ethos.adapters.store.state.schema import initialize_state_connection
from ethos.contracts.coordination import HolderBinding
from ethos.contracts.coordination import HolderRef
from ethos.contracts.coordination import LaneLease
from ethos.contracts.coordination import LeaseOperationRequest
from ethos.contracts.coordination import LeaseTakeoverRequest
from ethos.contracts.coordination import ref_names_session

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


class CommitUncertainError(RuntimeError):
    """A Lease write whose commit failed: whether it landed cannot be read from here.

    The lane it names is the code's detail, so a caller reports the store's refusal without
    having to read it back; the sqlite error is kept as the cause for its diagnostic.
    """

    def __init__(self, lane_ref: str, cause: sqlite3.Error) -> None:
        super().__init__(f"lease_commit_uncertain:{lane_ref}")
        self.lane_ref = lane_ref
        self.cause = cause


def _commit_or_uncertain(connection: sqlite3.Connection, lane_ref: str) -> None:
    """Commit one exact CAS; a failure leaves it open for `closing` to roll back unread.

    Nothing is known to have reached the file, but nothing is known to be missing either, so
    the caller learns an outcome it does not know rather than one the store refused.
    """
    try:
        connection.commit()
    except sqlite3.Error as error:
        raise CommitUncertainError(lane_ref, error) from error


def same_generation(left: LaneLease, right: LaneLease) -> bool:
    """Compare the four coordinates that name a Lease generation; the binding is not one."""
    return (
        left.lane_ref,
        left.holder_ref.serialize(),
        left.generation,
        left.expires_at,
    ) == (
        right.lane_ref,
        right.holder_ref.serialize(),
        right.generation,
        right.expires_at,
    )


def same_session(left: LaneLease, right: LaneLease) -> bool:
    """Return whether both Leases name the same session; a bound and an unbound one do not.

    The caller has already compared the four coordinates, so a bound/unbound pair is a declared
    run reacquiring a generation another session minted: the label it declares cannot prove it is
    that session — `self_identity_gaps` compared the same label already — so the pair is not the
    same session and the repair is the takeover. Neither bound is the declared basis, which the
    four coordinates alone decide.
    """
    if left.holder_binding is None or right.holder_binding is None:
        return left.holder_binding is None and right.holder_binding is None
    return (left.holder_binding.runtime, left.holder_binding.session_id) == (
        right.holder_binding.runtime,
        right.holder_binding.session_id,
    )


def recognition_gap(observed: LeaseObservation, lease: LaneLease, *, declared: bool = False) -> str:
    """Return why an existing Lease is not this mint's own generation; none when it is or is absent.

    The same four coordinates under another session's binding are that session's generation, so
    the gap names who holds it, and its step is the takeover rather than another reacquire. A
    binding row that cannot be read names no session either, and its own gap says the row exists
    unread: a surface that reports the store must not describe such a generation as one nobody
    ever bound, though the repair is the same rebind.

    A stored bound generation and a mint that binds nothing is a run holding no lineage. Only the
    declared basis may recognise it — a read that failed is not that basis — and only when the
    ref it declares names the session the binding records. `declared` is that basis, decided by
    the caller that observed the process's own identity.
    """
    if observed.state == "missing":
        return ""
    current = observed.lease
    if observed.state == "valid" and current is not None and same_generation(current, lease):
        if observed.binding_unreadable:
            return f"lease_binding_unreadable:{lease.lane_ref}"
        if current.holder_binding is None and lease.holder_binding is not None:
            # The stored generation binds nothing yet, so this mint's session may record its own
            # binding on it: the gap names the rebind, not another session's takeover.
            return f"lease_binding_missing:{lease.lane_ref}"
        if lease.holder_binding is None and current.holder_binding is not None:
            return declared_recognition(current, lease, declared=declared)
        return "" if same_session(current, lease) else f"lease_binding_mismatch:{lease.lane_ref}"
    return f"lease_reacquire_existing_lease:{observed.state}"


def declared_recognition(current: LaneLease, mint: LaneLease, *, declared: bool) -> str:
    """Name why a mint binding nothing does not own a stored bound generation; none when it does.

    Such a mint is the caller's run holding no lineage. Only the declared basis may recognise it —
    a read that failed mints nothing in the same way and is not that basis — and only when the
    ref it declares names the session the stored binding records.
    """
    binding = current.holder_binding
    named = binding is not None and ref_names_session(
        mint.holder_ref.serialize(), runtime=binding.runtime, session_id=binding.session_id
    )
    return "" if declared and named else f"lease_binding_mismatch:{mint.lane_ref}"


def acquire_lease(db_path: Path, *, lease: LaneLease) -> dict[str, object]:
    """Persist one minimal lane-to-holder relation."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("pragma foreign_keys = on")
        connection.execute("pragma journal_mode = wal")
        connection.execute("begin immediate")
        result = acquire_lease_from_connection(connection, lease=lease)
        connection.commit()
    return result


def acquire_lease_from_connection(
    connection: sqlite3.Connection,
    *,
    lease: LaneLease,
) -> dict[str, object]:
    """Insert one minimal Lease inside the caller's active transaction."""
    initialize_state_connection(connection)
    holder = lease.holder_ref.serialize()
    expires_at = lease.expires_at.isoformat()
    try:
        connection.execute(
            "insert into leases(lane_ref, holder_ref, generation, expires_at) values (?, ?, ?, ?)",
            (lease.lane_ref, holder, lease.generation, expires_at),
        )
    except sqlite3.IntegrityError as exc:
        msg = f"lane_lease_conflict:{lease.lane_ref}"
        raise ValueError(msg) from exc
    binding = record_binding(connection, lease, lease.holder_binding)
    return lease_record((lease.lane_ref, holder, lease.generation, expires_at, binding))


def acquire_or_recognize_lease(
    db_path: Path,
    *,
    lease: LaneLease,
    recheck: Callable[[], None],
    declared: bool = False,
) -> tuple[dict[str, object], bool]:
    """Insert missing coordination or recognize its exact four-coordinate postimage."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("pragma foreign_keys = on")
        connection.execute("begin immediate")
        initialize_state_connection(connection)
        observed = observe_lease_from_connection(connection, lease.lane_ref)
        if gap := recognition_gap(observed, lease, declared=declared):
            raise ValueError(gap)
        recognized = observed.state != "missing"
        recheck()
        result = (
            observed.record()
            if recognized
            else acquire_lease_from_connection(connection, lease=lease)
        )
        recheck()
        try:
            connection.commit()
        except sqlite3.Error as error:
            # A failed commit leaves the transaction open, and `closing` rolls it back; nothing
            # is known to have reached the file, but nothing is known to be missing either. The
            # caller reports this as an outcome it does not know, not one the store refused.
            raise CommitUncertainError(lease.lane_ref, error) from error
    return result, recognized


def apply_lease_operation(
    db_path: Path,
    *,
    request: LeaseOperationRequest,
    binding: HolderBinding | None = None,
) -> dict[str, object]:
    """Apply one exact renew, resume, or holder-transfer CAS.

    A renew or a resume mints the generation for the process that runs it, so it carries that
    process's binding; a process whose lineage carries none, such as the holder's detached run,
    keeps the binding the generation already had. A transfer mints the target's generation, whose
    binding the source cannot derive: that generation stays unbound until the target re-anchors
    it.
    """
    if request.operation not in {"renew", "resume", "transfer"}:
        msg = f"lease_operation_unknown:{request.operation}"
        raise ValueError(msg)
    if not request.apply:
        msg = f"lease_apply_required:{request.operation}"
        raise ValueError(msg)
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("pragma foreign_keys = on")
        connection.execute("begin immediate")
        row, current = expected_current_lease(
            connection,
            request=request,
            require_expired=request.operation == "resume",
        )
        replacement_binding = (
            None if request.operation == "transfer" else binding or current.holder_binding
        )
        if (
            row.holder_binding_json
            and current.holder_binding is None
            and replacement_binding is None
        ):
            # An unreadable binding row is refused, never erased: the next generation would
            # otherwise read as plainly unbound and the `holder_binding_unreadable` marker, with
            # the refusal it earns, would be gone. A transfer included — its generation binds
            # nothing, so writing it would drop the row.
            msg = f"lease_binding_unreadable:{current.lane_ref}"
            raise ValueError(msg)
        holder = (
            HolderRef.parse(request.target_holder_ref)
            if request.operation == "transfer"
            else current.holder_ref
        )
        replacement = LaneLease(
            lane_ref=current.lane_ref,
            holder_ref=holder,
            generation=current.generation + 1,
            expires_at=datetime.now(UTC) + timedelta(seconds=request.ttl_seconds),
            holder_binding=replacement_binding,
        )
        result = replace_exact_lease_from_connection(
            connection,
            current=row,
            replacement=replacement,
        )
        _commit_or_uncertain(connection, replacement.lane_ref)
    return result


def takeover_lease(
    db_path: Path,
    *,
    request: LeaseTakeoverRequest,
    binding: HolderBinding | None = None,
) -> dict[str, object]:
    """Apply one authorized holder replacement against the exact generation."""
    if not request.apply:
        msg = "lease_apply_required:takeover"
        raise ValueError(msg)
    operation = LeaseOperationRequest(
        operation="transfer",
        branch=request.branch,
        holder_ref=request.source_holder_ref,
        target_holder_ref=request.target_holder_ref,
        generation=request.generation,
        expires_at=request.expires_at,
        ttl_seconds=request.ttl_seconds,
        apply=True,
    )
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("pragma foreign_keys = on")
        connection.execute("begin immediate")
        row, current = expected_current_lease(
            connection,
            request=operation,
            require_expired=None,
        )
        # The caller observed the generation before this transaction; a rebind can land in
        # between without moving the four coordinates. Read the binding here, inside the write
        # lock, so a replacement never drops a session's binding it did not see.
        if binding is None and binding_recorded(connection, row):
            msg = f"lease_binding_unavailable:{request.branch}"
            raise ValueError(msg)
        replacement = LaneLease(
            lane_ref=current.lane_ref,
            holder_ref=HolderRef.parse(request.target_holder_ref),
            generation=current.generation + 1,
            expires_at=datetime.now(UTC) + timedelta(seconds=request.ttl_seconds),
            holder_binding=binding,
        )
        result = replace_exact_lease_from_connection(
            connection,
            current=row,
            replacement=replacement,
        )
        _commit_or_uncertain(connection, replacement.lane_ref)
    return result


def expected_current_lease(
    connection: sqlite3.Connection,
    *,
    request: LeaseOperationRequest,
    require_expired: bool | None,
) -> tuple[LeaseRow, LaneLease]:
    """Admit one exact four-coordinate Lease before mutation."""
    HolderRef.parse(request.holder_ref)
    initialize_state_connection(connection)
    observation = observe_lease_from_connection(connection, request.branch)
    if observation.state == "missing":
        msg = f"work_lane_missing_lease:{request.branch}"
        raise ValueError(msg)
    if observation.state == "unknown" or observation.row is None or observation.lease is None:
        msg = f"lease_unknown:{request.branch}"
        raise ValueError(msg)
    row, lease = observation.row, observation.lease
    expected = (request.branch, request.holder_ref, request.generation, request.expires_at)
    actual = (row.lane_ref, row.holder_ref, row.generation, row.expires_at)
    if expected != actual:
        msg = f"lease_generation_stale:{request.branch}"
        raise ValueError(msg)
    if require_expired is True and observation.state != "expired":
        msg = f"lease_not_expired:{request.branch}"
        raise ValueError(msg)
    if require_expired is False and observation.state != "valid":
        msg = f"lease_expired:{request.branch}"
        raise ValueError(msg)
    return row, lease


def replace_exact_lease_from_connection(
    connection: sqlite3.Connection,
    *,
    current: LeaseRow,
    replacement: LaneLease,
) -> dict[str, object]:
    """Replace one row through exact four-coordinate compare-and-swap."""
    if replacement.lane_ref != current.lane_ref:
        msg = f"lease_reissue_identity_mismatch:{current.lane_ref}"
        raise ValueError(msg)
    holder = replacement.holder_ref.serialize()
    expires_at = replacement.expires_at.isoformat()
    cursor = connection.execute(
        "update leases set holder_ref = ?, generation = ?, expires_at = ? "
        "where lane_ref = ? and holder_ref = ? and generation = ? and expires_at = ?",
        (
            holder,
            replacement.generation,
            expires_at,
            current.lane_ref,
            current.holder_ref,
            current.generation,
            current.expires_at,
        ),
    )
    if cursor.rowcount != 1:
        msg = f"lease_generation_stale:{current.lane_ref}"
        raise ValueError(msg)
    binding = record_binding(connection, replacement, replacement.holder_binding)
    return lease_record((current.lane_ref, holder, replacement.generation, expires_at, binding))


def record_binding(
    connection: sqlite3.Connection, lease: LaneLease, binding: HolderBinding | None
) -> str:
    """Record the binding a mint carries for its Lease, replacing whatever the lane had.

    A generation's binding is written by the process that mints it, in the same transaction. The
    row names all four coordinates of the Lease as stored, its expiry included, so the lane's
    earlier row never survives a later mint and never attaches to a Lease written without one,
    even one an earlier release mints again with the same holder and generation.

    A mint that carries a binding names a generation the store holds; when no row matches, the
    mint and the store disagree about state, so this refuses rather than leaving the lane bound
    to nothing, and the caller's transaction rolls back. The generation is checked before the
    lane's existing row is dropped, so a refusal leaves the store exactly as it was.
    """
    text = binding_json(binding)
    if text is None:
        drop_bindings(connection, lease.lane_ref)
        return ""
    holder = lease.holder_ref.serialize()
    stored = connection.execute(
        "select expires_at from leases where lane_ref = ? and holder_ref = ? and generation = ?",
        (lease.lane_ref, holder, lease.generation),
    ).fetchone()
    if stored is None:
        msg = f"lease_generation_stale:{lease.lane_ref}"
        raise ValueError(msg)
    drop_bindings(connection, lease.lane_ref)
    connection.execute(
        "insert into lease_bindings(lane_ref, holder_ref, generation, expires_at, binding_json) "
        "values (?, ?, ?, ?, ?)",
        (lease.lane_ref, holder, lease.generation, stored[0], text),
    )
    return text


def drop_bindings(connection: sqlite3.Connection, lane_ref: str) -> None:
    """Remove the lane's recorded binding, if any."""
    connection.execute("delete from lease_bindings where lane_ref = ?", (lane_ref,))


def binding_recorded(connection: sqlite3.Connection, lease: LeaseRow) -> bool:
    """Return whether a binding row names this exact generation, whether or not it is readable."""
    return (
        connection.execute(
            "select 1 from lease_bindings where lane_ref = ? and holder_ref = ? "
            "and generation = ? and expires_at = ?",
            (lease.lane_ref, lease.holder_ref, lease.generation, lease.expires_at),
        ).fetchone()
        is not None
    )
