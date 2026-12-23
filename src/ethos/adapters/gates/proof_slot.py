"""Admit one full proof per repository onto a host whose load leaves room for it.

A full proof that starts beside another full proof, or on a host already loaded by local CI
virtual machines or other test runs, fails its gates by timeout rather than by any defect. Its
readiness gates, static checks of a committed tree, run first without waiting. Admission then
waits before the first test or package gate runs: first for the repository's proof slot, then,
while holding it, for the host slot that every heavy local run shares, and then for both the 1-
and 5-minute load averages to fall within the limit, so a short lull between other jobs is not
mistaken for room. Work that the admitted proof starts joins its host admission. Waiting is
bounded, but the bound does not run while a live holder has the host slot, so the proof keeps its
place in that queue; contention that outlasts the bound ends the proof with a gap before any test
or package gate runs. A Work Lane that falls behind its candidate meanwhile could no longer land,
so its proof also ends there.
"""

import json
import math
import os
import time
from contextlib import ExitStack
from contextlib import contextmanager
from contextlib import suppress
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING

from filelock import FileLock
from filelock import Timeout

import ethos.repository.paradigm.parameters as parameters
from ethos.adapters.actor import process_actor
from ethos.adapters.gates.host_admission import AdmissionBound
from ethos.adapters.gates.host_admission import HostPlace
from ethos.adapters.gates.host_admission import exported
from ethos.adapters.gates.host_admission import read_host_declaration
from ethos.adapters.gates.host_admission import report_event
from ethos.adapters.repo.git import current_branch
from ethos.adapters.repo.git import is_ancestor
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.runtime.host_store import host_store_root
from ethos.adapters.store.state.schema import local_state_root
from ethos.contracts.branch.roles import ROLE_WORK_LANE
from ethos.contracts.branch.roles import load_branch_role_policy

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Generator
    from pathlib import Path

LOAD_LIMIT_VARIABLE = "ETHOS_PROOF_HOST_LOAD_LIMIT"
CONTENDED = "proof_admission_contended"
STALE = "candidate_base_stale"
_LIMIT_INVALID = "proof_host_load_limit_invalid"
_POLL_SECONDS = 15.0


@dataclass(frozen=True)
class SlotAdmission:
    """How long a full proof waited and the host load it was admitted at."""

    waited_seconds: float
    load: float | None
    limit: float | None


def effective_load_limit() -> tuple[float | None, str]:
    """Return the admitted 1-minute host load and where it was declared; `0` disables the check.

    A run's explicit variable comes first, then the host declaration, which GUI-launched agents and
    launchd jobs read too. Otherwise half the CPUs stay free for others: a full proof's own test
    workers fill the rest, and a busier host stretches its slowest tests past their timeout.
    """
    raw = os.environ.get(LOAD_LIMIT_VARIABLE, "")
    if raw:
        try:
            value = float(raw)
        except ValueError:
            value = math.nan
        if not math.isfinite(value) or value < 0:
            raise ValueError(_LIMIT_INVALID)
        return value or None, "environment"
    cpus = os.cpu_count() or 1
    root = host_store_root()
    declared = None if root is None else read_host_declaration(root, cpus=cpus).load_limit
    if declared is not None:
        return declared, "host.toml"
    return max(1.0, cpus / 2), "default"


def host_load() -> float | None:
    """Observe the 1-minute load average, or None where the host reports none."""
    try:
        return os.getloadavg()[0]
    except OSError:
        return None


def candidate_current(root: Path, *, head: str) -> Callable[[], bool]:
    """Judge whether a Work Lane head still contains its candidate; other checkouts do.

    Landing requires the candidate in the lane's history. A clone without the candidate
    branch has nothing to fall behind.
    """
    policy = load_branch_role_policy(root)
    if policy.role_for_branch(current_branch(root)) != ROLE_WORK_LANE:
        return lambda: True
    ref = f"refs/heads/{policy.candidate_branch}^{{commit}}"

    def current() -> bool:
        # A non-None environment keeps this read out of the invocation's shared reads, which
        # nothing in the wait loop ends, so each poll sees a candidate another lane just moved.
        candidate = ref_head(root, ref, environment={})
        return not candidate or is_ancestor(root, candidate, head)

    return current


def landing_guard(
    root: Path, *, head: str, clock: Callable[[], float] = time.monotonic
) -> Callable[[], None]:
    """Refuse a running proof once its lane can no longer land.

    Its caller may ask many times a second; the candidate is read once a poll interval.
    """
    current = candidate_current(root, head=head)
    asked = clock()

    def require_current() -> None:
        nonlocal asked
        if clock() - asked < _POLL_SECONDS:
            return
        asked = clock()
        if not current():
            raise ValueError(STALE)

    return require_current


def _holder(path: Path) -> dict[str, object] | None:
    """Read who holds the slot; a missing or half-written record is simply unknown."""
    with suppress(OSError, ValueError):
        holder = json.loads(path.read_text(encoding="utf-8"))
        return holder if isinstance(holder, dict) else None
    return None


def _release(slot: FileLock, holder: Path) -> None:
    """Free the repository's slot if this proof holds it, its record first.

    A record that cannot be removed holds no next proof: the slot goes, and the next holder
    writes its own record over it.
    """
    if slot.is_locked:
        with suppress(OSError):
            holder.unlink(missing_ok=True)
        slot.release()


def _earlier_calm(
    earlier: tuple[float, float | None] | None, limit: float | None, started: float
) -> int:
    """Count a caller's sample as the first calm one: within the limit and one interval old."""
    if earlier is None or limit is None or earlier[1] is None:
        return 0
    return int(earlier[1] <= limit and started - earlier[0] >= _POLL_SECONDS)


def _waiting(*, acquired: bool, hosted: bool, entered: bool) -> str:
    """What a full proof waits for now: its slot, a holder of the host slot, the load, or nothing.

    A proof that has its slot and is not in the host queue yet is behind nobody. It waits for
    nothing that it could name, so it reports nothing and its bound runs.
    """
    if not acquired:
        return "slot_held"
    if hosted:
        return "host_load"
    return "host_slot_held" if entered else ""


@contextmanager
def admitted_full_proof(
    root: Path,
    *,
    head: str,
    current: Callable[[], bool] | None = None,
    limit: Callable[[], tuple[float | None, str]] = effective_load_limit,
    load: Callable[[], float | None] = host_load,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    seconds: float | None = None,
    report: Callable[[dict[str, object]], None] = report_event,
    earlier: tuple[float, float | None] | None = None,
) -> Generator[SlotAdmission]:
    """Hold the repository's proof slot once host load allows; release it when the proof ends.

    ``earlier`` is a load sample with its clock time, taken by the caller before the proof's
    readiness gates. A calm one that is at least one poll interval old is the first of the two
    calm samples, so a proof that meets a quiet host and a free slot does not wait an interval.
    """
    admitted_limit, limit_source = limit()
    seconds = parameters.seconds("admission", seconds)
    base_current = current or candidate_current(root, head=head)
    state = local_state_root(root)
    state.mkdir(parents=True, exist_ok=True)
    slot = FileLock(state / "proof-slot.lock", mode=0o600)
    holder = state / "proof-slot.json"
    place = HostPlace(root, "ethos prove", operation="proof.run", owner=process_actor())
    started = clock()
    bound = AdmissionBound(clock)
    acquired = False
    reason = ""
    # Any wait for a slot or a busy sample below ends this run of calm samples.
    calm = _earlier_calm(earlier, admitted_limit, started)
    with ExitStack() as releases:
        # The last exit pushed runs first: the host place goes, then the repository's slot,
        # which an OS error while leaving the queue must not keep.
        releases.callback(_release, slot, holder)
        releases.push(place.leave_on_exit)
        while True:
            if not base_current():
                raise ValueError(STALE)
            if not acquired:
                with suppress(Timeout):
                    slot.acquire(blocking=False)
                    acquired = True
                    record = {"pid": os.getpid(), "head": head, "since": datetime.now(UTC)}
                    holder.write_text(json.dumps(record, default=str), encoding="utf-8")
            hosted = acquired and place.admitted()
            observed = load() if hosted and admitted_limit is not None else None
            if hosted and (admitted_limit is None or observed is None):
                break
            # One calm sample between busy phases is not room; two consecutive ones are.
            calm = (
                calm + 1
                if observed is not None
                and admitted_limit is not None
                and observed <= admitted_limit
                else 0
            )
            if calm >= 2:
                break
            waiting = _waiting(acquired=acquired, hosted=hosted, entered=place.entered)
            if waiting and waiting != reason:
                reason = waiting
                held = place.holder() if waiting == "host_slot_held" else None
                report(
                    {
                        "event": "proof_admission_waiting",
                        "head": head,
                        "reason": waiting,
                        "load": observed,
                        "limit": admitted_limit,
                        "limit_source": limit_source,
                        "holder": held if acquired else _holder(holder),
                    }
                )
            # Behind a live holder of the host slot the bound does not run: the proof keeps its
            # place, and the load wait that follows has what the wait for its slot left.
            remaining = bound.remaining(seconds, held=waiting == "host_slot_held")
            if remaining <= 0:
                raise ValueError(
                    f"{CONTENDED}:load={observed}:limit={admitted_limit}:source={limit_source}"
                    if hosted
                    else place.contention()
                    if acquired
                    else CONTENDED
                )
            sleep(min(_POLL_SECONDS, remaining))
        admission = SlotAdmission(round(clock() - started, 1), observed, admitted_limit)
        report(
            {
                "event": "proof_admission_granted",
                "head": head,
                "load_measured": observed is not None,
                "limit_source": limit_source,
                **admission.__dict__,
            }
        )
        with exported(place.environment()):
            yield admission
