"""The bounded cause a Lease command reports when the state store refuses its write.

The survey found no installed tool for it: three skills matched on unrelated words
(changelog-miner, convergence-engine, release-notes), no CLI covers it, and the module is four
lines inside the command package that needs it.
"""

from __future__ import annotations

import sqlite3


def store_unavailable_diagnostic(error: sqlite3.Error) -> dict[str, str]:
    """Name a store refusal by its sqlite condition, never by the store's own message.

    The message of a ``sqlite3.Error`` names no code and may carry the database path, which no
    result prints. Its condition name tells a locked store from a schema mismatch; an error
    without one is its class.
    """
    return {
        "kind": "store_unavailable",
        "message": str(getattr(error, "sqlite_errorname", "") or type(error).__name__),
    }
