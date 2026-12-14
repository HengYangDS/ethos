"""The bounded cause a Lease command reports when the state store refuses its write.

The survey found no installed tool for it: three skills matched on unrelated words
(changelog-miner, convergence-engine, release-notes), no CLI covers it, and the module is four
lines inside the command package that needs it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import sqlite3


def store_unavailable_diagnostic(error: sqlite3.Error) -> dict[str, str]:
    """Name a store refusal by its sqlite condition, never by its message.

    The store's message names no code and may carry the database path, which no result prints.
    Its condition name tells a locked store from a schema mismatch; an error without one is its
    class.
    """
    name = getattr(error, "sqlite_errorname", "") or type(error).__name__
    return {"kind": "store_unavailable", "message": str(name)}
