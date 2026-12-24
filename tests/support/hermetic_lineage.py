"""The host's agent runtime is not a test's, in a child process as in the test process itself."""

import os
from dataclasses import replace
from typing import TYPE_CHECKING
from typing import cast

import ethos.adapters.holder_identity as holder_identity

if TYPE_CHECKING:
    import pathlib
    from collections.abc import Callable
    from collections.abc import Mapping
    from typing import Any

    from ethos.adapters.holder_identity import ProcessEntry


def harness_runtime_entries(
    entries: Mapping[int, ProcessEntry], start: int
) -> dict[int, ProcessEntry]:
    """Return the agent runtimes on the ancestor chain of `start`, by pid."""
    seen: set[int] = set()
    found: dict[int, ProcessEntry] = {}
    pid = start
    while (entry := entries.get(pid)) is not None and pid not in seen:
        seen.add(pid)
        if entry.name in holder_identity.AGENT_RUNTIMES:
            found[pid] = entry
        pid = entry.parent
    return found


def hermetic_lineage(
    real: Callable[..., Mapping[int, ProcessEntry]],
    harness: Mapping[int, ProcessEntry],
    start: int | None = None,
    *,
    proc_root: object = None,
) -> dict[int, ProcessEntry]:
    """Read the lineage a case sees: the host's own agent runtime ancestors are not runtimes.

    Only the host harness's own process is renamed: a table a case stubs keeps its runtime
    entries even when one reuses a harness pid.
    """
    entries = dict(real(start, proc_root=proc_root))
    for pid, host in harness.items():
        entry = entries.get(pid)
        if entry is not None and (entry.name, entry.parent, entry.started) == (
            host.name,
            host.parent,
            host.started,
        ):
            entries[pid] = replace(entry, name="harness", markers={})
    return entries


def install_hermetic_lineage() -> None:
    """Make this process read the lineage without the host's runtime ancestors.

    For a child process a test starts, such as a Git hook: the test process's own fixture masks
    the harness there, and a child that runs product code directly reads the real process table.
    Installing twice wraps the already masked lineage, which leaves it unchanged.
    """
    current = holder_identity.native_lineage
    harness = harness_runtime_entries(current(), os.getpid())

    def native_lineage(
        start: int | None = None, *, proc_root: pathlib.Path | None = None
    ) -> Mapping[int, ProcessEntry]:
        return hermetic_lineage(current, harness, start, proc_root=proc_root)

    holder_identity.native_lineage = cast("Any", native_lineage)
