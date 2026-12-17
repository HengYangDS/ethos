"""The refusal a Lease command reports when the state store or the caller's identity fails it."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import sqlite3


def store_refusal(branch: str, error: sqlite3.Error) -> tuple[list[str], list[dict[str, str]]]:
    """Name a store refusal of a Lease write: its registered code and its sqlite condition."""
    return [f"lease_store_unavailable:{branch}"], [store_unavailable_diagnostic(error)]


def store_unavailable_diagnostic(error: sqlite3.Error) -> dict[str, str]:
    """Name a store refusal by its sqlite condition, never by its message.

    The store's message names no code and may carry the database path, which no result prints.
    Its condition name tells a locked store from a schema mismatch; an error without one is its
    class.
    """
    name = getattr(error, "sqlite_errorname", "") or type(error).__name__
    return {"kind": "store_unavailable", "message": str(name)}


def identity_unreadable_diagnostic(error: BaseException) -> dict[str, str]:
    """Name a caller identity that cannot be read by the error's class, never its message."""
    return {"kind": "identity_unreadable", "message": type(error).__name__}
