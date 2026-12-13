"""Derive the holder identity a lane write can present again, from the caller's own lineage.

Every tool call of an agent session runs in a shell below that session's harness process. The
harness carries its session marker in its own environment, and a child cannot alter its parent's,
so the nearest ancestor whose executable is a declared agent runtime is evidence the caller's own
environment cannot mint: an inherited variable, a copied label or an exported marker in the
caller's own shell is never consulted. A caller that runs a copy of a runtime's binary under that
runtime's name, with a forged marker, can still become its own ancestor and present the session
the marker names; that same-user boundary is stated in the Change's Non-Goals. A platform without
a process-table reader yields no identity, and admission treats that as a weaker basis rather
than as a match.
"""

import os
import pathlib
import re
import subprocess
import sys
from collections.abc import Callable
from collections.abc import Mapping
from collections.abc import Sequence
from dataclasses import dataclass
from dataclasses import field
from dataclasses import replace
from datetime import UTC
from datetime import datetime

from ethos.adapters.actor import TAKEOVER_STEP
from ethos.adapters.actor import handoff_step
from ethos.adapters.actor import process_actor
from ethos.adapters.actor import rebind_step
from ethos.contracts.coordination import HolderBinding
from ethos.contracts.coordination import HolderRef
from ethos.contracts.outcome import refused_gaps
from ethos.repository.paradigm.parameters import seconds

# The agent runtimes this module recognises, by the accounting name the process table reports and
# the variable that runtime sets in its own environment. A copy of a runtime binary with a forged
# marker is a deliberate same-user act outside this boundary, as an owner of the host could
# equally act inside the real session's process.
SESSION_MARKERS = {"claude": "CLAUDE_CODE_HOST_SESSION_ID"}
# Every agent runtime ends the walk, whether or not it declares a marker: a process below Codex
# acts for that Codex session, which this module cannot name, so its basis is declared and never
# the session of a runtime further up.
AGENT_RUNTIMES = frozenset({*SESSION_MARKERS, "codex"})
_LINEAGE_STEPS = 64
# The table carries no environment; only the nearest runtime ancestor's own entry is read with one.
_PS_TABLE = ("ps", "-axo", "pid=,ppid=,lstart=,ucomm=")
_PS_ENVIRONMENT = {"LC_ALL": "C", "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"}
# `ps` pads the start time into fixed columns and the accounting name into sixteen.
_PS_ENTRY = re.compile(r"^([A-Z][a-z]{2} [A-Z][a-z]{2} [ 0-9]\d [0-9:]{8} \d{4})\s+(\S+)$")
_PS_LINE = re.compile(
    r"^\s*(\d+)\s+(\d+)\s+([A-Z][a-z]{2} [A-Z][a-z]{2} [ 0-9]\d [0-9:]{8} \d{4})\s+(\S+)\s*$"
)
_LINUX_PROCESS = re.compile(r"^[0-9]+$")
_PATH = "PATH"


@dataclass(frozen=True, slots=True)
class ProcessEntry:
    """One observed process: parent, start time, accounting name and whitelisted markers."""

    pid: int
    parent: int
    started: str
    name: str
    markers: Mapping[str, str] = field(default_factory=dict)


DERIVED = "derived"
DECLARED = "declared"
UNAVAILABLE = "unavailable"
# The ref segment a runtime that names sessions uses for its own session instance.
SESSION_INSTANCE_KIND = "session"
# The refusals that say who may write a lane, as opposed to the state of the lane itself.
_IDENTITY_GAPS = frozenset(
    {
        "lease_holder_mismatch",
        "lease_binding_missing",
        "lease_binding_mismatch",
        "lease_holder_ref_contradicts_derived_identity",
        "lease_identity_unavailable",
    }
)


@dataclass(frozen=True, slots=True)
class HolderIdentity:
    """The derived holder, or the fact that the caller's lineage carries no runtime marker."""

    runtime: str = ""
    session_id: str = ""
    control_pid: int = 0
    control_started_at: str = ""

    @property
    def derived(self) -> bool:
        """Return whether this identity came from an observed ancestor, not from the caller."""
        return bool(self.session_id)


def holder_identity(
    process_id: int | None = None, *, lineage: Mapping[int, ProcessEntry] | None = None
) -> HolderIdentity:
    """Return the identity of the nearest agent runtime above a process, walking its parents."""
    observed = native_lineage() if lineage is None else lineage
    current = os.getpid() if process_id is None else process_id
    entry = observed.get(current)
    for _ in range(_LINEAGE_STEPS):
        if entry is None or entry.parent <= 0:
            return HolderIdentity()
        entry = observed.get(entry.parent)
        if entry is None:
            return HolderIdentity()
        if entry.name not in AGENT_RUNTIMES:
            continue
        marker = SESSION_MARKERS.get(entry.name, "")
        if not marker:
            return HolderIdentity()
        if value := entry.markers.get(marker, ""):
            return HolderIdentity(
                runtime=entry.name,
                session_id=value,
                control_pid=entry.pid,
                control_started_at=entry.started,
            )
    return HolderIdentity()


def identity_basis(
    process_id: int | None = None, *, lineage: Mapping[int, ProcessEntry] | None = None
) -> str:
    """Return how the caller's identity is known: derived from an ancestor, or only declared.

    A platform that provides no process table, or one the reader cannot read, yields
    `unavailable` rather than a weaker claim: the decision states that nothing about the caller
    was observed instead of treating the caller's own label as an observation.
    """
    observed = native_lineage() if lineage is None else lineage
    if holder_identity(process_id, lineage=observed).derived:
        return DERIVED
    return DECLARED if observed else UNAVAILABLE


def minted_binding(*, recorded_at: datetime | None = None) -> HolderBinding | None:
    """Return the binding this process can mint, or none when its lineage carries no identity."""
    identity = holder_identity()
    if not identity.derived:
        return None
    return HolderBinding(
        runtime=identity.runtime,
        session_id=identity.session_id,
        control_pid=identity.control_pid,
        control_started_at=identity.control_started_at,
        recorded_at=datetime.now(UTC) if recorded_at is None else recorded_at,
    )


def _session_ref(holder_ref: str, runtime: str) -> HolderRef | None:
    """Return the ref when it names a session of `runtime`, as its kind or as its namespace.

    Both shapes are in use: `agent:claude:session:<id>` names the runtime as its namespace and
    `claude:desktop:session:<id>` as its kind. Any other ref names no session of that runtime.
    """
    try:
        ref = HolderRef.parse(holder_ref)
    except ValueError:
        return None
    named = runtime in {ref.kind, ref.namespace} and ref.instance_kind == SESSION_INSTANCE_KIND
    return ref if named else None


def names_own_session(holder_ref: str, identity: HolderIdentity) -> bool:
    """Return whether a ref names exactly the session a derived identity carries."""
    ref = _session_ref(holder_ref, identity.runtime) if identity.derived else None
    return ref is not None and ref.opaque_id == identity.session_id


def declared_identity_gap(holder_ref: str) -> str:
    """Return the gap when a declared ref names another session than the caller's own lineage.

    A runtime that names sessions must be named by the session its ancestor carries: the ref's
    session segment has to equal the observed id exactly. Any other ref shape is left to the
    caller's own validation, and a platform without a derived identity has nothing to contradict.
    """
    identity = holder_identity()
    ref = _session_ref(holder_ref, identity.runtime) if identity.derived else None
    if ref is None or ref.opaque_id == identity.session_id:
        return ""
    return f"lease_holder_ref_contradicts_derived_identity:{ref.serialize()}"


def self_identity_gaps(declared_ref: str, branch: str) -> tuple[str, ...]:
    """Return the gaps that keep this process from acting as the declared holder ref on `branch`.

    The declared actor must name the ref, as before; where the caller's lineage carries a derived
    identity, the ref must also not name another session than that lineage's own.
    """
    gaps = [] if process_actor() == declared_ref else [f"lease_holder_mismatch:{branch}"]
    if contradiction := declared_identity_gap(declared_ref):
        gaps.append(contradiction)
    return tuple(gaps)


def holder_gaps(
    lease: Mapping[str, object],
    *,
    branch: str = "",
    actor: str | None = None,
    identity: HolderIdentity | None = None,
) -> tuple[str, ...]:
    """Return the gaps that keep this caller from writing the Lease's lane.

    The declared actor must name the holder, as before, but that label is no longer enough:
    where the caller's lineage carries a derived identity, the Lease must record a binding and
    that binding must name the caller's own session. A Lease without one is refused outright;
    recovery is the holder's `lane lease rebind --authorize --apply` or an authorized takeover.
    A caller whose lineage carries no identity keeps only the declared comparison, and every
    decision says so through its identity basis: a platform without an ancestry source, a
    runtime without a declared marker, and the holder's own detached runs (a proof or a landing
    that outlives the session's process tree) are all such callers. A bound Lease is never
    decided on the label because its reader failed: when this platform's table cannot be read
    at all, a bound Lease is refused until it can.
    """
    observed = holder_identity() if identity is None else identity
    branch = branch or str(lease.get("lane_ref") or "")
    declared = process_actor() if actor is None else actor
    matched = bool(declared) and declared == lease.get("holder_ref")
    gaps = [] if matched else [f"lease_holder_mismatch:{branch}"]
    binding = lease.get("holder_binding")
    if not observed.derived:
        if identity is None and isinstance(binding, Mapping) and not native_lineage():
            gaps.append(f"lease_identity_unavailable:{branch}")
    elif not isinstance(binding, Mapping):
        gaps.append(f"lease_binding_missing:{branch}")
    elif (str(binding.get("runtime") or ""), str(binding.get("session_id") or "")) != (
        observed.runtime,
        observed.session_id,
    ):
        gaps.append(f"lease_binding_mismatch:{branch}")
    return tuple(dict.fromkeys(gaps))


def identity_gaps_of(gaps: Sequence[str]) -> tuple[str, ...]:
    """Return the gaps that say who may write a lane, in their order."""
    return tuple(gap for gap in gaps if gap.partition(":")[0] in _IDENTITY_GAPS)


def identity_refusal(error: BaseException, *, otherwise: str) -> list[str]:
    """Return every identity gap a refusal carries, or `otherwise` for any other refusal.

    Who may write the lane is the one fact its caller can act on, so a handler that names its own
    failures passes these on whole instead of folding them into its own code.
    """
    return list(identity_gaps_of(refused_gaps(error))) or [otherwise]


def identity_step(
    gaps: Sequence[str],
    *,
    root: pathlib.Path | None,
    branch: str,
    lease: Mapping[str, object],
    actor: str,
    identity: HolderIdentity | None = None,
) -> str:
    """Return the one step that resolves a refusal's identity gaps, or none when they name none.

    Every surface that refuses a lane write names its recovery here. A label that names another
    holder is that holder's to hand off; a Lease bound to another session is a takeover decision;
    an unbound Lease is rebound by the session its label names, and by any other caller only
    through a takeover, since a rebind admits nobody else. Without a lane root no handoff can be
    named, and a Lease whose coordinates cannot be read names no rebind.
    """
    codes = {gap.partition(":")[0] for gap in gaps}
    if "lease_holder_mismatch" in codes:
        return handoff_step(root, branch, lease, actor) if root is not None else ""
    if "lease_binding_mismatch" in codes:
        return TAKEOVER_STEP
    if "lease_binding_missing" not in codes:
        return ""
    observed = holder_identity() if identity is None else identity
    if names_own_session(str(lease.get("holder_ref") or ""), observed):
        return rebind_step(root, branch, lease)
    return TAKEOVER_STEP


def identity_holds(identity: HolderIdentity) -> bool:
    """Return whether the anchor that minted `identity` is still the same live process.

    One process's own entry is read, so a long-lived caller can check its identity on every
    call: a restarted session leaves a dead or reused anchor, and a marker exported later does
    not move it.
    """
    if not identity.derived:
        return True
    entry = _process_entry(identity.control_pid)
    return bool(
        entry and entry.started == identity.control_started_at and entry.name == identity.runtime
    )


def _process_entry(pid: int) -> ProcessEntry | None:
    """Read one process's entry from the platform's own table; none when it cannot."""
    if sys.platform == "darwin":
        return _darwin_entry(pid)
    if sys.platform.startswith("linux"):
        return _linux_entry(pid)
    return None


def _darwin_entry(pid: int) -> ProcessEntry | None:
    command = ("ps", "-o", "lstart=,ucomm=", "-p", str(pid))
    try:
        completed = subprocess.run(
            command,
            env=_PS_ENVIRONMENT,
            capture_output=True,
            check=False,
            timeout=seconds("probe"),
        )
    except OSError, subprocess.SubprocessError:
        return None
    text = completed.stdout.decode(errors="replace").strip()
    match = _PS_ENTRY.match(text)
    if not match:
        return None
    return ProcessEntry(pid=pid, parent=0, started=match.group(1), name=match.group(2))


def native_lineage() -> Mapping[int, ProcessEntry]:
    """Read the process table the current platform provides; empty when it provides none.

    The table carries no environment. The markers are read afterwards from this process's own
    runtime ancestors only, so no other process's environment is ever read.
    """
    if sys.platform == "darwin":
        return _with_ancestor_markers(_darwin_lineage(), _darwin_markers)
    if sys.platform.startswith("linux"):
        return _with_ancestor_markers(_linux_lineage(), _linux_markers)
    return {}


def _with_ancestor_markers(
    entries: Mapping[int, ProcessEntry], read: Callable[[ProcessEntry], dict[str, str]]
) -> Mapping[int, ProcessEntry]:
    """Add the markers of the runtime ancestors the walk reaches, up to the first naming one."""
    updated = dict(entries)
    entry = entries.get(os.getpid())
    for _ in range(_LINEAGE_STEPS):
        entry = entries.get(entry.parent) if entry is not None and entry.parent > 0 else None
        if entry is None or (entry.name in AGENT_RUNTIMES and entry.name not in SESSION_MARKERS):
            break
        if entry.name in SESSION_MARKERS and (markers := read(entry)):
            updated[entry.pid] = replace(entry, markers=markers)
            break
    return updated


def _markers(command: str, name: str) -> dict[str, str]:
    """Keep only the runtime's own marker from a command line that `ps` joins with its env.

    `ps` prints the arguments before the environment, so the last token that sets the variable is
    the environment's; an argument that spells the same assignment comes earlier and is ignored.
    """
    variable = SESSION_MARKERS.get(name)
    if not variable:
        return {}
    prefix = f"{variable}="
    values = [token[len(prefix) :] for token in command.split() if token.startswith(prefix)]
    value = values[-1].strip() if values else ""
    return {variable: value} if value else {}


def _ps(command: tuple[str, ...]) -> str:
    """Run one `ps` read in the C locale; empty when it cannot run or ends without output."""
    try:
        completed = subprocess.run(
            command,
            env=_PS_ENVIRONMENT,
            capture_output=True,
            check=False,
            timeout=seconds("probe"),
        )
    except OSError, subprocess.SubprocessError:
        return ""
    return completed.stdout.decode(errors="replace")


def _darwin_lineage() -> Mapping[int, ProcessEntry]:
    return _parse_darwin(_ps(_PS_TABLE))


def _darwin_markers(entry: ProcessEntry) -> dict[str, str]:
    """Read one runtime ancestor's own command line and environment, and keep its marker."""
    return _markers(_ps(("ps", "eww", "-o", "command=", "-p", str(entry.pid))), entry.name)


def _parse_darwin(text: str) -> Mapping[int, ProcessEntry]:
    entries: dict[int, ProcessEntry] = {}
    for line in text.splitlines():
        match = _PS_LINE.match(line)
        if not match:
            continue
        pid = int(match.group(1))
        entries[pid] = ProcessEntry(
            pid=pid, parent=int(match.group(2)), started=match.group(3), name=match.group(4)
        )
    return entries


def _linux_lineage() -> Mapping[int, ProcessEntry]:
    entries: dict[int, ProcessEntry] = {}
    try:
        names = [item.name for item in pathlib.Path("/proc").iterdir()]
    except OSError:
        return {}
    for name in names:
        if not _LINUX_PROCESS.match(name):
            continue
        entry = _linux_entry(int(name))
        if entry is not None:
            entries[entry.pid] = entry
    return entries


def _linux_entry(pid: int) -> ProcessEntry | None:
    try:
        stat = _read_text(f"/proc/{pid}/stat")
        comm = _read_text(f"/proc/{pid}/comm").strip()
    except OSError:
        return None
    close = stat.rfind(")")
    fields = stat[close + 2 :].split() if close >= 0 else []
    if len(fields) < 20:
        return None
    return ProcessEntry(pid=pid, parent=int(fields[1]), started=fields[19], name=comm)


def _linux_markers(entry: ProcessEntry) -> dict[str, str]:
    variable = SESSION_MARKERS.get(entry.name)
    if not variable:
        return {}
    prefix = f"{variable}=".encode()
    try:
        raw = _read_bytes(f"/proc/{entry.pid}/environ")
    except OSError:
        return {}
    for token in raw.split(b"\0"):
        if token.startswith(prefix):
            value = token[len(prefix) :].decode(errors="replace").strip()
            return {variable: value} if value else {}
    return {}


def _read_text(path: str) -> str:
    with pathlib.Path(path).open(encoding="utf-8", errors="replace") as handle:
        return handle.read()


def _read_bytes(path: str) -> bytes:
    with pathlib.Path(path).open("rb") as handle:
        return handle.read()
