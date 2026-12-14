"""The command that repairs a state-schema gap, and the reset its most severe form needs.

The survey found nothing that covers this: no installed skill or CLI renders the command, and the
module is thirty lines beside the Lease material it serves. It lives apart from `guidance` because
the admission authority imports it and `guidance` imports that authority's store reader.
"""

from __future__ import annotations

import shlex
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path


# The schema gaps a hook install clears only with an explicit state reset behind it.
SCHEMA_RESET_GAPS = frozenset(
    {"state_schema_migration_requires_reset", "state_reset_authorization_required"}
)


def schema_repair_command(repo: Path | None, gaps: Sequence[str]) -> str:
    """Name the hook install that repairs a schema gap, with the reset it is admitted by.

    A schema that must be reset refuses an install without `--reset-state --authorize`, so the
    step names both; the repair never repeats the command that just refused.
    """
    reset = any(gap in SCHEMA_RESET_GAPS for gap in gaps)
    return shlex.join(
        (
            "ethos",
            "hook",
            "install",
            *(("--root", repo.resolve().as_posix()) if repo is not None else ()),
            *(("--reset-state", "--authorize") if reset else ()),
            "--json",
        )
    )
