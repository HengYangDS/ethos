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

from ethos.adapters.actor import ACTOR_STEP
from ethos.adapters.actor import BINDING_UNREADABLE_STEP
from ethos.adapters.actor import TAKEOVER_STEP
from ethos.adapters.actor import handoff_step
from ethos.adapters.actor import process_actor
from ethos.adapters.actor import rebind_step
from ethos.contracts.coordination import SESSION_INSTANCE_KIND
from ethos.contracts.coordination import HolderBinding
from ethos.contracts.coordination import HolderRef
from ethos.contracts.coordination import ref_names_session
from ethos.contracts.coordination import ref_runtime
from ethos.contracts.coordination import session_ref
from ethos.contracts.outcome import refused_gaps
from ethos.repository.paradigm.parameters import seconds

# The agent runtimes this module recognises: the accounting name the process table reports, and
# the variable that runtime sets in its own environment, empty when it declares none. Adding a
# runtime is one row here; no rule below names a runtime. A copy of a runtime binary with a
# forged marker is a deliberate same-user act outside this boundary, as an owner of the host
# could equally act inside the real session's process.
RUNTIME_MARKERS: Mapping[str, str] = {
    "claude": "CLAUDE_CODE_HOST_SESSION_ID",
    "codex": "",
}
# The nearest agent runtime ends the walk, whether or not it declares or carries a marker: a
# process below it acts for that runtime's session, so a runtime further up is never consulted.
# A runtime that declares none is observed by its name alone, so a process below it is admitted
# on its declared label (design D6).
AGENT_RUNTIMES = frozenset(RUNTIME_MARKERS)
# Only the runtimes that declare a marker: their ancestor's environment is read for it.
SESSION_MARKERS = {name: variable for name, variable in RUNTIME_MARKERS.items() if variable}
_LINEAGE_STEPS = 64
# The table carries no environment; only the nearest runtime ancestor's own entry is read with one.
_PS_TABLE = ("ps", "-axo", "pid=,ppid=,lstart=,ucomm=")
_PS_ENVIRONMENT = {"LC_ALL": "C", "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"}
# `ps` pads the start time into fixed columns; the accounting name, the last column, can hold
# spaces (`Code Helper (Plu`), so it runs to the end of the line.
_PS_ENTRY = re.compile(r"^([A-Z][a-z]{2} [A-Z][a-z]{2} [ 0-9]\d [0-9:]{8} \d{4})\s+(\S.*)$")
_PS_LINE = re.compile(
    r"^\s*(\d+)\s+(\d+)\s+([A-Z][a-z]{2} [A-Z][a-z]{2} [ 0-9]\d [0-9:]{8} \d{4})\s+(\S.*?)\s*$"
)
_LINUX_PROCESS = re.compile(r"^[0-9]+$")
# The Linux process table, read when the caller names no root of its own.
_LINUX_PROC_ROOT = pathlib.Path("/proc")


@dataclass(frozen=True, slots=True)
class ProcessEntry:
    """One observed process: parent, start time, accounting name and whitelisted markers.

    `markers` is None for a runtime whose own environment could not be read.
    """

    pid: int
    parent: int
    started: str
    name: str
    markers: Mapping[str, str] | None = field(default_factory=dict)


PROCESS_READ = "read"
PROCESS_ABSENT = "absent"
PROCESS_UNREADABLE = "unreadable"


@dataclass(frozen=True, slots=True)
class ProcessRead:
    """One process-table read: the entry it found, or why the table yielded none.

    `absent` is a table that was read and holds no entry for the pid, which is a process that
    has exited; `unreadable` is a table or entry that could not be read, which says nothing
    about the process. A caller that repairs `absent` by restarting must not be told the same
    for `unreadable`.
    """

    state: str
    entry: ProcessEntry | None = None


DERIVED = "derived"
DECLARED = "declared"
UNAVAILABLE = "unavailable"
# The refusals that say who may write a lane, as opposed to the state of the lane itself.
_IDENTITY_GAPS = frozenset(
    {
        "lease_holder_mismatch",
        "lease_binding_missing",
        "lease_binding_unreadable",
        "lease_binding_mismatch",
        "lease_holder_ref_contradicts_derived_identity",
        "lease_holder_ref_names_another_runtime",
        "lease_identity_unavailable",
    }
)
# The identity gaps whose subject is the lane they refuse; a contradicting ref names a holder ref.
_REF_IDENTITY_GAPS = frozenset(
    {"lease_holder_ref_contradicts_derived_identity", "lease_holder_ref_names_another_runtime"}
)
_LANE_IDENTITY_GAPS = _IDENTITY_GAPS - _REF_IDENTITY_GAPS


@dataclass(frozen=True, slots=True)
class HolderIdentity:
    """The derived holder, or the fact that the caller's lineage carries no runtime marker.

    `unavailable` records that the reading itself failed: the table was empty, an entry on the
    way to the nearest runtime was missing (the caller's own included), or that runtime's own
    environment could not be read. Nothing was then observed about the caller.
    """

    runtime: str = ""
    session_id: str = ""
    control_pid: int = 0
    control_started_at: str = ""
    unavailable: bool = False

    @property
    def derived(self) -> bool:
        """Return whether this identity came from an observed ancestor, not from the caller."""
        return bool(self.session_id)


def holder_identity(
    process_id: int | None = None,
    *,
    lineage: Mapping[int, ProcessEntry] | None = None,
    proc_root: pathlib.Path | None = None,
) -> HolderIdentity:
    """Return the identity of the nearest agent runtime above a process, walking its parents.

    The nearest runtime ends the walk: its own marker names the session, and a runtime that
    declares none or carries none names no session, so no runtime further up is consulted.
    `proc_root` names the table a Linux caller reads, so a test supplies its own tree.
    """
    start = os.getpid() if process_id is None else process_id
    observed = native_lineage(start, proc_root=proc_root) if lineage is None else lineage
    read, runtime = _nearest_runtime(observed, start)
    if not observed or not read:
        return HolderIdentity(unavailable=True)
    return HolderIdentity() if runtime is None else _runtime_identity(runtime)


# The parents that end a walk without an entry: the kernel's children name 0, and an init the
# table does not show names 1. Any other parent missing from the table is a reading that failed.
_ROOT_PARENTS = frozenset({0, 1})


def _nearest_runtime(
    entries: Mapping[int, ProcessEntry], start: int
) -> tuple[bool, ProcessEntry | None]:
    """Walk up from one process to its nearest agent runtime; the process itself is not one.

    Return whether every step was read, and the runtime, none when the walk reaches the root. A
    missing entry on the way, the starting process's own included, means the runtime above it
    was not observed, and so does a walk its step bound ends: a cycle in a table read while it
    changed, or a chain deeper than any process tree, reached no root.
    """
    entry = entries.get(start)
    if entry is None:
        return False, None
    for _ in range(_LINEAGE_STEPS):
        parent = entries.get(entry.parent)
        if parent is None:
            return entry.parent in _ROOT_PARENTS, None
        if parent.name in AGENT_RUNTIMES:
            return True, parent
        entry = parent
    return False, None


def _runtime_identity(entry: ProcessEntry) -> HolderIdentity:
    """Return the session the nearest runtime's own marker names, if it declares and carries one.

    The runtime's name is kept whether or not it declares a marker: a Codex process names no
    session, and the name is still the one runtime its holder ref may name.
    """
    if entry.markers is None:
        return HolderIdentity(unavailable=True)
    variable = RUNTIME_MARKERS.get(entry.name, "")
    value = entry.markers.get(variable, "") if variable else ""
    if not value:
        return HolderIdentity(runtime=entry.name)
    return HolderIdentity(
        runtime=entry.name,
        session_id=value,
        control_pid=entry.pid,
        control_started_at=entry.started,
    )


def identity_basis(
    process_id: int | None = None, *, lineage: Mapping[int, ProcessEntry] | None = None
) -> str:
    """Return how the caller's identity is known: derived from an ancestor, or only declared.

    A platform that provides no process table, a table the reader cannot read, or a nearest
    runtime whose environment it cannot read yields `unavailable` rather than a weaker claim: the
    decision states that nothing about the caller was observed instead of treating the caller's
    own label as an observation.
    """
    return identity_basis_of(holder_identity(process_id, lineage=lineage))


def identity_basis_of(identity: HolderIdentity) -> str:
    """Return how one already-observed identity is known, so basis and decision share a read."""
    if identity.derived:
        return DERIVED
    return UNAVAILABLE if identity.unavailable else DECLARED


def declared_identity(*, identity: HolderIdentity | None = None) -> bool:
    """Return whether this process presents the declared basis: a lineage with no marker.

    A read that failed is not the declared basis, so every caller that decides on a label alone
    asks here rather than treating "no binding minted" as "declared". A caller that also mints a
    binding passes the identity it read, so both answers come from one process-table read.
    """
    observed = holder_identity() if identity is None else identity
    return not observed.derived and not observed.unavailable


def minted_binding(
    *, identity: HolderIdentity | None = None, recorded_at: datetime | None = None
) -> HolderBinding | None:
    """Return the binding this process can mint, or none when its lineage carries no identity."""
    observed = holder_identity() if identity is None else identity
    if not observed.derived:
        return None
    return HolderBinding(
        runtime=observed.runtime,
        session_id=observed.session_id,
        control_pid=observed.control_pid,
        control_started_at=observed.control_started_at,
        recorded_at=datetime.now(UTC) if recorded_at is None else recorded_at,
    )


def names_own_session(holder_ref: str, identity: HolderIdentity) -> bool:
    """Return whether a ref names exactly the session a derived identity carries."""
    if not identity.derived:
        return False
    return ref_names_session(holder_ref, runtime=identity.runtime, session_id=identity.session_id)


def _another_runtime_gap(holder_ref: str, observed: HolderIdentity) -> str:
    """Return the gap when a ref names a runtime other than the one the caller was observed under.

    A caller observed under one runtime acts only under refs that name that runtime, whatever the
    ref names and whether or not the observed runtime declares a session marker. A caller with no
    runtime above it, such as a detached proof, observes none and keeps the declared comparison.
    """
    named = ref_runtime(holder_ref)
    if not observed.runtime or not named or named == observed.runtime:
        return ""
    return f"lease_holder_ref_names_another_runtime:{holder_ref}"


def declared_identity_gap(holder_ref: str) -> str:
    """Return the gap when a declared ref names another runtime or session than the caller's own.

    A runtime that names sessions must be named by the session its ancestor carries: the ref's
    session segment has to equal the observed id exactly. Any other ref shape is left to the
    caller's own validation, and a platform without a derived identity has nothing to contradict.
    A ref that names another declared runtime than the one observed is refused whether or not a
    session was derived.
    """
    identity = holder_identity()
    if gap := _another_runtime_gap(holder_ref, identity):
        return gap
    ref = session_ref(holder_ref, runtime=identity.runtime) if identity.derived else None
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
    decided on the label because its reader failed: when the identity could not be read, a Lease
    that records a binding, readable or not, is refused until it can. A binding row this release
    cannot read names no session either, and its own gap says the row exists unread: the repair is
    the same rebind, and a surface that reports the store neither hides that a row exists nor
    calls the lane unbound.
    """
    observed = holder_identity() if identity is None else identity
    branch = branch or str(lease.get("lane_ref") or "")
    declared = process_actor() if actor is None else actor
    matched = bool(declared) and declared == lease.get("holder_ref")
    gaps = [] if matched else [f"lease_holder_mismatch:{branch}"]
    # Only a caller claiming the Lease's own ref is refused for that ref's runtime: a foreign
    # holder is refused by the mismatch and its handoff, which it can act on.
    if matched and (gap := _another_runtime_gap(str(lease.get("holder_ref") or ""), observed)):
        gaps.append(gap)
    binding = lease.get("holder_binding")
    if not observed.derived:
        if observed.unavailable and (
            isinstance(binding, Mapping) or lease.get("holder_binding_unreadable")
        ):
            gaps.append(f"lease_identity_unavailable:{branch}")
    elif gap := _binding_gap(binding, lease, branch, observed):
        gaps.append(gap)
    return tuple(dict.fromkeys(gaps))


def _binding_gap(
    binding: object,
    lease: Mapping[str, object],
    branch: str,
    observed: HolderIdentity,
) -> str:
    """Name what keeps a derived caller from a lane, from the binding the Lease records.

    A row this release cannot read names no session, and its own gap says the row exists unread;
    a readable row that names another session is that session's generation.
    """
    if not isinstance(binding, Mapping):
        return (
            f"lease_binding_unreadable:{branch}"
            if lease.get("holder_binding_unreadable")
            else f"lease_binding_missing:{branch}"
        )
    if (str(binding.get("runtime") or ""), str(binding.get("session_id") or "")) != (
        observed.runtime,
        observed.session_id,
    ):
        return f"lease_binding_mismatch:{branch}"
    return ""


def identity_gaps_of(gaps: Sequence[str]) -> tuple[str, ...]:
    """Return the gaps that say who may write a lane, in their order."""
    return tuple(gap for gap in gaps if gap.partition(":")[0] in _IDENTITY_GAPS)


def identity_lane(gaps: Sequence[str]) -> str:
    """Return the lane the first lane-scoped identity gap names; empty when none names one."""
    lanes = (gap.partition(":") for gap in gaps)
    return next((lane for code, _, lane in lanes if code in _LANE_IDENTITY_GAPS), "")


def lease_identity_gaps(
    lease: Mapping[str, object], *, declared_ref: str, branch: str
) -> tuple[str, ...]:
    """Return who-may-write gaps against an observed Lease, or the declared self without one.

    A Lease whose row reads, live or expired, is compared with this process's declared actor and
    lineage as `holder_gaps` does; the request's own ref is a coordinate its caller compares with
    the Lease. An absent or unreadable Lease names no generation whose binding could be compared,
    and its state gap refuses the lane; the caller must still be the holder its request declares.
    """
    if lease.get("lease_state") in {"valid", "expired"}:
        return holder_gaps(lease, branch=branch)
    return self_identity_gaps(declared_ref, branch)


def identity_refusal(error: BaseException, *, otherwise: str) -> list[str]:
    """Return every identity gap a refusal carries, then `otherwise` for anything else it carries.

    Who may write the lane is the fact its caller can act on, so a handler that names its own
    failures passes these on whole. A refusal that carries any other gap, or none of these, keeps
    the handler's own code beside them, so an effect's failure still reads as one.
    """
    gaps = refused_gaps(error)
    identity = list(identity_gaps_of(gaps))
    return identity if len(identity) == len(gaps) else [*identity, otherwise]


def _own_ref(observed: HolderIdentity) -> str:
    """Return the caller's own ref, or none when its session marker cannot be written as one.

    A marker whose runtime or session id holds a character a ref forbids raises while the ref is
    built; the caller still gets its refusal and a step, never that exception.
    """
    try:
        return HolderRef(
            kind="agent",
            namespace=observed.runtime,
            instance_kind=SESSION_INSTANCE_KIND,
            opaque_id=observed.session_id,
        ).serialize()
    except ValueError:
        return ""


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

    Every surface that refuses a lane write names its recovery here. A declared ref that
    contradicts the derived session cannot act at all, so it leads whatever the Lease records; a
    label that names another holder is that holder's to hand off, while a label that names the
    caller's own ref can only be the process running under another actor, which names that actor;
    a Lease bound to another session is a takeover decision; an unbound Lease is rebound by the
    session its label names, and by any other caller only through a takeover, since a rebind
    admits nobody else. An identity that cannot be read names the session to run from. Without a
    lane root or a Lease no handoff can be named, a Lease whose coordinates cannot be read names
    no rebind, and a marker that cannot be written as a ref names nothing.
    """
    codes = {gap.partition(":")[0] for gap in gaps}
    if "lease_holder_ref_contradicts_derived_identity" in codes:
        return _contradiction_step(holder_identity() if identity is None else identity)
    if "lease_holder_ref_names_another_runtime" in codes:
        return _another_runtime_step(holder_identity() if identity is None else identity)
    if "lease_holder_mismatch" in codes:
        holder = str(lease.get("holder_ref") or "").strip()
        if not holder:
            # No Lease records a holder, so the mismatch is between the process and the label it
            # runs under — `self_identity_gaps` raises it on a lane that has no Lease yet — and
            # the repair is that label's own. No handoff can be named without a holder to name.
            return ACTOR_STEP
        if holder == actor:
            # The Lease names this caller's own ref, so nothing is there to hand off: the
            # mismatch is between the process and the label it runs under, and the step is
            # that label's own.
            return ACTOR_STEP
        return _handoff_or_nothing(root, branch, lease, actor)
    return _identity_step_for(codes, root=root, branch=branch, lease=lease, identity=identity)


def _identity_step_for(
    codes: set[str],
    *,
    root: pathlib.Path | None,
    branch: str,
    lease: Mapping[str, object],
    identity: HolderIdentity | None,
) -> str:
    """Return the step for a refusal whose binding, not its label, the caller has to settle."""
    if "lease_binding_mismatch" in codes:
        return TAKEOVER_STEP
    if "lease_identity_unavailable" in codes:
        return (
            "the caller's own identity cannot be read from this process: run the command "
            "from the session whose marker this install reads, then retry"
        )
    if "lease_binding_unreadable" in codes:
        # The row exists and this release cannot read it. A takeover refuses such a generation,
        # so only the session its label names may replace the row, through the same rebind.
        observed = holder_identity() if identity is None else identity
        owns = names_own_session(str(lease.get("holder_ref") or ""), observed)
        return rebind_step(root, branch, lease) if owns else BINDING_UNREADABLE_STEP
    if "lease_binding_missing" not in codes:
        return ""
    # A missing binding: the session its label names rebinds; any other caller takes over.
    observed = holder_identity() if identity is None else identity
    owns = names_own_session(str(lease.get("holder_ref") or ""), observed)
    return rebind_step(root, branch, lease) if owns else TAKEOVER_STEP


def _handoff_or_nothing(
    root: pathlib.Path | None, branch: str, lease: Mapping[str, object], actor: str
) -> str:
    """Render the handoff that moves another holder's Lease to this caller, or nothing."""
    return handoff_step(root, branch, lease, actor) if root is not None else ""


def _another_runtime_step(observed: HolderIdentity) -> str:
    """Return the step for a ref that names another runtime than the one observed."""
    own = _own_ref(observed) if observed.derived else ""
    if own:
        return (
            f"the declared ref names another runtime: this caller runs under {observed.runtime}; "
            f"its own ref is {own}"
        )
    return (
        f"the declared ref names another runtime: this command runs under {observed.runtime}; "
        "declare the ref of the session it runs in"
    )


def _contradiction_step(observed: HolderIdentity) -> str:
    """Return the step for a declared ref that names another session than the observed one."""
    if not observed.derived:
        return (
            "the declared ref names another session: declare the ref of the session this "
            "command runs in"
        )
    own = _own_ref(observed)
    # When the marker was read but cannot be written as a ref, this caller cannot declare itself
    # as a holder or as a takeover target, and no step of its own can succeed: no step is named,
    # and the caller falls back to reading the lane's status.
    return f"the declared ref names another session: this caller's own ref is {own}" if own else ""


# How the anchor that minted an identity stands when it is read again. `absent` is an identity
# taken from the caller's declared label: it has no anchor, so a read has nothing to confirm.
ANCHOR_HELD = "held"
ANCHOR_CHANGED = "changed"
ANCHOR_UNREADABLE = "unreadable"
ANCHOR_ABSENT = "absent"
# The states in which a caller may still act for an identity: the anchor is the same live
# process, or the identity was taken from the caller's declared label and has none to read.
HOLDING_ANCHOR_STATES = frozenset({ANCHOR_HELD, ANCHOR_ABSENT})


def identity_anchor_state(
    identity: HolderIdentity, *, proc_root: pathlib.Path | None = None
) -> str:
    """Return how the anchor that minted `identity` stands when it is read again.

    One process's own entry is read, so a long-lived caller can check its identity on every
    call: a restarted session leaves a dead or reused anchor, which is `changed` because a
    restart repairs it. A table or entry that could not be read is `unreadable`, and a restart
    does not change that. An identity whose own read failed is `unreadable` too: it is not the
    declared basis, which is what a lineage holding no marker reads as.
    """
    if identity.unavailable:
        return ANCHOR_UNREADABLE
    if not identity.derived:
        return ANCHOR_ABSENT
    read = _read_process(identity.control_pid, proc_root=proc_root)
    if read.state == PROCESS_ABSENT:
        return ANCHOR_CHANGED
    if read.state != PROCESS_READ or read.entry is None:
        return ANCHOR_UNREADABLE
    same = read.entry.started == identity.control_started_at and read.entry.name == identity.runtime
    return ANCHOR_HELD if same else ANCHOR_CHANGED


def _read_process(pid: int, *, proc_root: pathlib.Path | None = None) -> ProcessRead:
    """Read one process's entry from the platform's own table, and say when it found none."""
    if sys.platform == "darwin":
        return _darwin_read(pid)
    if sys.platform.startswith("linux"):
        return _linux_read(pid, _LINUX_PROC_ROOT if proc_root is None else proc_root)
    return ProcessRead(PROCESS_UNREADABLE)


def _darwin_read(pid: int) -> ProcessRead:
    text, status = _ps_read(("ps", "-o", "lstart=,ucomm=", "-p", str(pid)))
    if status is None:
        return ProcessRead(PROCESS_UNREADABLE)
    if status < 0:
        # `ps` was killed by a signal: it did not answer the question.
        return ProcessRead(PROCESS_UNREADABLE)
    if status > 1:
        # Any other non-zero status means `ps` itself failed (a bad argument, resource
        # exhaustion, a vendor with another convention); only 1 is "no matching process".
        return ProcessRead(PROCESS_UNREADABLE)
    if status == 1:
        return ProcessRead(PROCESS_ABSENT)
    match = _PS_ENTRY.match(text.strip())
    if not match:
        return ProcessRead(PROCESS_UNREADABLE)
    return ProcessRead(
        PROCESS_READ,
        ProcessEntry(pid=pid, parent=0, started=match.group(1), name=match.group(2)),
    )


def native_lineage(
    start: int | None = None, *, proc_root: pathlib.Path | None = None
) -> Mapping[int, ProcessEntry]:
    """Read the process table the current platform provides; empty when it provides none.

    The table carries no environment. The markers are read afterwards from the nearest runtime
    above `start` (this process by default) only, so no other process's environment is read.
    `proc_root` names the table a Linux caller reads, so a test supplies its own tree.
    """
    origin = os.getpid() if start is None else start
    if sys.platform == "darwin":
        return _with_ancestor_markers(_darwin_lineage(), _darwin_markers, origin)
    if sys.platform.startswith("linux"):
        lineage = _linux_lineage(proc_root)
        return _with_ancestor_markers(
            lineage, lambda entry: _linux_markers(entry, proc_root), origin
        )
    return {}


def _with_ancestor_markers(
    entries: Mapping[int, ProcessEntry],
    read: Callable[[ProcessEntry], dict[str, str] | None],
    start: int,
) -> Mapping[int, ProcessEntry]:
    """Add the nearest runtime ancestor's own markers; none when its environment cannot be read."""
    _read, runtime = _nearest_runtime(entries, start)
    if runtime is None or not RUNTIME_MARKERS.get(runtime.name):
        return entries
    return {**entries, runtime.pid: replace(runtime, markers=read(runtime))}


def _markers(command: str, name: str) -> dict[str, str]:
    """Keep only the runtime's own marker from a command line that `ps` joins with its env.

    `ps` prints the arguments before the environment, so the last token that sets the variable is
    the environment's; an argument that spells the same assignment comes earlier and is ignored.
    """
    variable = SESSION_MARKERS[name]
    prefix = f"{variable}="
    values = [token[len(prefix) :] for token in command.split() if token.startswith(prefix)]
    value = values[-1].strip() if values else ""
    return {variable: value} if value else {}


def _ps_read(command: tuple[str, ...]) -> tuple[str, int | None]:
    """Run one `ps` read in the C locale: its text and exit status, or none when it did not run."""
    try:
        completed = subprocess.run(
            command,
            env=_PS_ENVIRONMENT,
            capture_output=True,
            check=False,
            timeout=seconds("probe"),
        )
    except OSError, subprocess.SubprocessError:
        return "", None
    return completed.stdout.decode(errors="replace"), completed.returncode


def _ps(command: tuple[str, ...]) -> str:
    """Run one `ps` read in the C locale; empty when it cannot run or ends without output."""
    return _ps_read(command)[0]


def _darwin_lineage() -> Mapping[int, ProcessEntry]:
    return _parse_darwin(_ps(_PS_TABLE))


def _darwin_markers(entry: ProcessEntry) -> dict[str, str] | None:
    """Read one runtime ancestor's own command line and environment, and keep its marker.

    `ps eww` prints the arguments before the environment and joins both with spaces, so an
    argument that spells the assignment cannot be told from the environment's own value. The
    arguments are read once more on their own; when they spell it, the environment's value is
    unknowable and the identity is unavailable rather than taken from a prompt. A live process
    always prints its command line, so no output means the read failed (the process exited, `ps`
    timed out or could not run): none, not an empty set of markers. So does the accounting name
    alone in parentheses, which `ps` prints when it may not read arguments and environment.
    """
    variable = SESSION_MARKERS[entry.name]
    prefix = f"{variable}="
    command = _ps(("ps", "eww", "-o", "command=", "-p", str(entry.pid))).strip()
    unread = not command or (command.startswith("(") and command.endswith(")"))
    if unread:
        return None
    # The same width as the environment read, so an argument near the end of a long command line
    # is present in both or neither; without `ww` the last column stops at the caller's terminal
    # width, and an argument past that cut would be missed here and read from `ps eww` instead.
    arguments = _ps(("ps", "-ww", "-o", "command=", "-p", str(entry.pid))).strip()
    if not arguments or (arguments.startswith("(") and arguments.endswith(")")):
        # A live process always prints its command line; no output means the read failed (the
        # process exited or `ps` could not run), and a parenthesised name means it may not read
        # the arguments. Neither proves the arguments spell nothing, so the identity is
        # unavailable rather than taken from the environment's last assignment.
        return None
    if any(token.startswith(prefix) for token in arguments.split()):
        return None
    return _markers(command, entry.name)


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


def _linux_lineage(proc_root: pathlib.Path | None = None) -> Mapping[int, ProcessEntry]:
    root = _LINUX_PROC_ROOT if proc_root is None else proc_root
    if not root.is_dir():
        return {}
    entries: dict[int, ProcessEntry] = {}
    try:
        names = [item.name for item in root.iterdir()]
    except OSError:
        return {}
    for name in names:
        if not _LINUX_PROCESS.match(name):
            continue
        read = _linux_entry(int(name), root)
        if read.entry is not None:
            entries[read.entry.pid] = read.entry
    return entries


def _linux_read(pid: int, root: pathlib.Path) -> ProcessRead:
    """Read one `/proc` entry: a missing entry is a process that exited, not a failed read."""
    if not root.is_dir():
        # No table at all: nothing was read, so nothing is known about the process.
        return ProcessRead(PROCESS_UNREADABLE)
    return _linux_entry(pid, root)


def _linux_entry(pid: int, root: pathlib.Path) -> ProcessRead:
    """Read one entry of a table the caller has already found: absent, unreadable or read."""
    directory = root / str(pid)
    try:
        stat = (directory / "stat").read_text(encoding="utf-8", errors="replace")
        comm = (directory / "comm").read_text(encoding="utf-8", errors="replace").strip()
    except FileNotFoundError:
        return ProcessRead(PROCESS_ABSENT if not directory.exists() else PROCESS_UNREADABLE)
    except OSError:
        return ProcessRead(PROCESS_UNREADABLE)
    close = stat.rfind(")")
    fields = stat[close + 2 :].split() if close >= 0 else []
    if len(fields) < 20:
        return ProcessRead(PROCESS_UNREADABLE)
    try:
        parent = int(fields[1])
    except ValueError:
        # A field this reader cannot parse is a read it cannot complete, not a missing process.
        return ProcessRead(PROCESS_UNREADABLE)
    return ProcessRead(
        PROCESS_READ, ProcessEntry(pid=pid, parent=parent, started=fields[19], name=comm)
    )


def _linux_markers(
    entry: ProcessEntry, proc_root: pathlib.Path | None = None
) -> dict[str, str] | None:
    """Read one runtime ancestor's own environment and keep its marker; none when it cannot."""
    root = _LINUX_PROC_ROOT if proc_root is None else proc_root
    variable = SESSION_MARKERS[entry.name]
    prefix = f"{variable}=".encode()
    try:
        raw = (root / str(entry.pid) / "environ").read_bytes()
    except OSError:
        return None
    for token in raw.split(b"\0"):
        if token.startswith(prefix):
            value = token[len(prefix) :].decode(errors="replace").strip()
            return {variable: value} if value else {}
    return {}
