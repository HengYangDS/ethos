"""Minimal Lane Lease read model."""

import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING
from typing import Any
from typing import Literal

from ethos.adapters.store.state.schema import binding_table_state
from ethos.adapters.store.state.schema import read_only_state_uri
from ethos.adapters.store.state.schema import validate_current_lease_schema
from ethos.contracts.coordination import HolderBinding
from ethos.contracts.coordination import LaneLease

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True, slots=True)
class LeaseRow:
    """One exact persisted Lease relation."""

    lane_ref: str
    holder_ref: str
    generation: int
    expires_at: str
    holder_binding_json: str = ""


@dataclass(frozen=True, slots=True)
class LeaseObservation:
    """One strict Lease observation with four terminal states."""

    state: Literal["valid", "expired", "unknown", "missing"]
    subject: str
    row: LeaseRow | None = None
    lease: LaneLease | None = None
    error: str = ""

    @property
    def binding_unreadable(self) -> bool:
        """Return whether the Lease records a binding row that this release cannot read as one."""
        recorded = self.row is not None and bool(self.row.holder_binding_json)
        return recorded and self.lease is not None and self.lease.holder_binding is None

    def record(self) -> dict[str, Any]:
        """Project only the minimal relation and its observation state."""
        if self.row is None:
            return {"subject": self.subject, "lease_state": self.state}
        result: dict[str, Any] = {
            "subject": self.row.lane_ref,
            "lease_state": self.state,
            "lane_ref": self.row.lane_ref,
            "holder_ref": self.row.holder_ref,
            "generation": self.row.generation,
            "expires_at": self.row.expires_at,
        }
        if self.lease is not None and self.lease.holder_binding is not None:
            result["holder_binding"] = self.lease.holder_binding.model_dump(mode="json")
        if self.binding_unreadable:
            result["holder_binding_unreadable"] = True
        if self.error:
            result["error"] = self.error
        return result


def lease_observations(
    db_path: Path, *, observed_at: datetime | None = None
) -> list[LeaseObservation]:
    if not db_path.exists():
        return []
    observed = observed_at or datetime.now(UTC)
    return [observe_lease_row(row, observed_at=observed) for row in lease_rows(db_path)]


def observe_lease(
    db_path: Path, subject: str, *, observed_at: datetime | None = None
) -> LeaseObservation:
    if not db_path.exists():
        return LeaseObservation(state="missing", subject=subject)
    with closing(sqlite3.connect(read_only_state_uri(db_path), uri=True)) as connection:
        if not validate_current_lease_schema(connection):
            return LeaseObservation(state="missing", subject=subject)
        return observe_lease_from_connection(connection, subject, observed_at=observed_at)


def observe_lease_unknown(db_path: Path, subject: str) -> LeaseObservation:
    """Read one Lease for a report: a store that cannot be read is unknown, never its failure.

    A refusal the store itself names — `state_schema_lease_index_present`, a misplaced trigger —
    keeps its message, so the caller can pass a registered code on as it stands; any other
    runtime or store error is named by its class. An absent store or schema stays the ordinary
    `missing` read.
    """
    try:
        return observe_lease(db_path, subject)
    except RuntimeError as error:
        return LeaseObservation("unknown", subject, error=str(error))
    except (OSError, sqlite3.Error) as error:
        return LeaseObservation("unknown", subject, error=type(error).__name__)


def observe_lease_from_connection(
    connection: sqlite3.Connection,
    subject: str,
    *,
    observed_at: datetime | None = None,
) -> LeaseObservation:
    row = connection.execute(
        f"{_lease_select(connection)} where leases.lane_ref = ?", (subject,)
    ).fetchone()
    return (
        LeaseObservation(state="missing", subject=subject)
        if row is None
        else observe_lease_row(row, observed_at=observed_at)
    )


def observe_lease_row(
    row: sqlite3.Row | tuple[Any, ...], *, observed_at: datetime | None = None
) -> LeaseObservation:
    try:
        exact = lease_row(row)
    except (TypeError, ValueError) as error:
        # The row itself carries no generation this release can compare, so it names no exact
        # relation to report beside the refusal.
        return LeaseObservation("unknown", str(row[0]), error=str(error))
    try:
        lease = LaneLease(
            lane_ref=exact.lane_ref,
            holder_ref=exact.holder_ref,
            generation=exact.generation,
            expires_at=datetime.fromisoformat(exact.expires_at),
            holder_binding=binding_from_json(exact.holder_binding_json),
        )
    except (TypeError, ValueError) as error:
        return LeaseObservation("unknown", exact.lane_ref, exact, error=str(error))
    observed = observed_at or datetime.now(UTC)
    state: Literal["valid", "expired"] = (
        "expired" if lease.expires_at.astimezone(UTC) <= observed else "valid"
    )
    return LeaseObservation(state, exact.lane_ref, exact, lease)


def lease_rows(db_path: Path) -> list[sqlite3.Row | tuple[Any, ...]]:
    with closing(sqlite3.connect(read_only_state_uri(db_path), uri=True)) as connection:
        if not validate_current_lease_schema(connection):
            return []
        return _select_lease_rows(connection)


def lease_record(row: sqlite3.Row | tuple[Any, ...]) -> dict[str, Any]:
    observation = observe_lease_row(row)
    if observation.state == "unknown":
        msg = f"lease_unknown:{observation.subject}"
        raise ValueError(msg)
    return observation.record()


def lease_row(row: sqlite3.Row | tuple[Any, ...]) -> LeaseRow:
    binding = row[4] if len(row) > 4 else None
    return LeaseRow(
        str(row[0]),
        str(row[1]),
        _exact_generation(row[2]),
        str(row[3]),
        "" if binding is None else str(binding),
    )


def _exact_generation(value: object) -> int:
    """Read the persisted generation exactly; anything else leaves the row unreadable.

    The generation is the token every exact swap compares, so a value this release did not
    mint cannot be coerced to a number it can compare: a stored text that read as 0 would
    report the Lease valid at a generation no writer ever issued. The observation turns this
    into `unknown`, which every caller already refuses.
    """
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    msg = f"lease_generation_unreadable:{value!r}"
    raise TypeError(msg)


def binding_json(binding: HolderBinding | None) -> str | None:
    """Serialize one holder binding for its own row; an unbound Lease keeps none."""
    return None if binding is None else binding.model_dump_json()


def binding_from_json(text: str) -> HolderBinding | None:
    """Parse the recorded binding; empty or unreadable leaves the Lease without one.

    A row this release cannot read names no session it can compare. Refusing the whole Lease
    instead would leave no command that recovers the lane, while a generation without a
    readable binding is rebound by the session its label names, or taken over, and either
    replaces the row. The observation still records that a row exists (`binding_unreadable`),
    so a reader that refuses a bound Lease refuses this one too.
    """
    try:
        return HolderBinding.model_validate_json(text) if text else None
    except ValueError:
        return None


def _select_lease_rows(
    connection: sqlite3.Connection,
) -> list[sqlite3.Row | tuple[Any, ...]]:
    return connection.execute(f"{_lease_select(connection)} order by leases.lane_ref").fetchall()


_UNBOUND_SELECT = (
    "select leases.lane_ref, leases.holder_ref, leases.generation, leases.expires_at, null "
    "from leases"
)
# A binding row this release cannot read is named by a value no binding parses to, so
# `binding_from_json` returns None and `binding_unreadable` reports the row as unreadable
# rather than unbound.
_UNREADABLE_SELECT = (
    "select leases.lane_ref, leases.holder_ref, leases.generation, leases.expires_at, "
    "'ethos:binding-unreadable' from leases"
)
_BOUND_SELECT = (
    "select leases.lane_ref, leases.holder_ref, leases.generation, leases.expires_at, "
    "lease_bindings.binding_json from leases "
    "left join lease_bindings on lease_bindings.lane_ref = leases.lane_ref "
    "and lease_bindings.holder_ref = leases.holder_ref "
    "and lease_bindings.generation = leases.generation "
    "and lease_bindings.expires_at = leases.expires_at"
)


def _lease_select(connection: sqlite3.Connection) -> str:
    """Select each Lease with the binding recorded for its exact holder and generation, if any.

    Only an absent table reads as unbound. A table of another shape reads as a binding this
    release cannot parse, so the observation marks it unreadable instead of unbound and the
    holder check refuses a caller that cannot show the binding the Lane records.
    """
    state = binding_table_state(connection)
    if state == "readable":
        return _BOUND_SELECT
    if state == "absent":
        return _UNBOUND_SELECT
    return _UNREADABLE_SELECT
