"""The bounded cause a Lease command reports when the state store refuses its write.

The survey found no installed tool for it: three skills matched on unrelated words
(changelog-miner, convergence-engine, release-notes), no CLI covers it, and the module is four
lines inside the command package that needs it.
"""

from __future__ import annotations

import errno
import sqlite3


def store_unavailable_diagnostic(error: sqlite3.Error | OSError) -> dict[str, str]:
    """Name a store refusal by its sqlite condition or errno name, never by its message.

    The message of either error names no code and may carry the database or directory path,
    which no result prints. Its condition name tells a locked store from a schema mismatch and
    a full disk from a permission refusal; an error without one is its class.
    """
    name = getattr(error, "sqlite_errorname", "") or errno.errorcode.get(
        getattr(error, "errno", 0) or 0
    )
    return {"kind": "store_unavailable", "message": str(name or type(error).__name__)}
