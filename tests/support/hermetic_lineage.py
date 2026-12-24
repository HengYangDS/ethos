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


def runtime_ancestor_pids(entries: Mapping[int, ProcessEntry], start: int) -> frozenset[int]:
    """Return the pids of agent runtimes on the ancestor chain of `start`."""
    seen: set[int] = set()
    pids: set[int] = set()
    pid = start
    while (entry := entries.get(pid)) is not None and pid not in seen:
        seen.add(pid)
        if entry.name in holder_identity.AGENT_RUNTIMES:
            pids.add(pid)
        pid = entry.parent
    return frozenset(pids)


def hermetic_lineage(
    real: Callable[..., Mapping[int, ProcessEntry]],
    pids: frozenset[int],
    start: int | None = None,
    *,
    proc_root: object = None,
) -> dict[int, ProcessEntry]:
    """Read the lineage a case sees: the host's own agent runtime ancestors are not runtimes.

    A table a case stubs carries none of these pids, so it passes through unchanged; the real
    table has the harness's runtime ancestors renamed to a name no runtime table declares.
    """
    entries = dict(real(start, proc_root=proc_root))
    for pid in pids & entries.keys():
        if entries[pid].name in holder_identity.AGENT_RUNTIMES:
            entries[pid] = replace(entries[pid], name="harness", markers={})
    return entries


def install_hermetic_lineage() -> None:
    """Make this process read the lineage without the host's runtime ancestors.

    For a child process a test starts, such as a Git hook: the test process's own fixture masks
    the harness there, and a child that runs product code directly reads the real process table.
    Installing twice wraps the already masked lineage, which leaves it unchanged.
    """
    current = holder_identity.native_lineage
    pids = runtime_ancestor_pids(current(), os.getpid())

    def native_lineage(
        start: int | None = None, *, proc_root: pathlib.Path | None = None
    ) -> Mapping[int, ProcessEntry]:
        return hermetic_lineage(current, pids, start, proc_root=proc_root)

    holder_identity.native_lineage = cast("Any", native_lineage)
