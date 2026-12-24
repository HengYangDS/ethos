"""The holder identity derives from a runtime ancestor, never from what the caller declares."""

import os
import subprocess
import sys

import pytest

from ethos.adapters.actor import BINDING_UNREADABLE_STEP
from ethos.adapters.actor import TAKEOVER_STEP
from ethos.adapters.actor import handoff_step
from ethos.adapters.actor import rebind_step
from ethos.adapters.holder_identity import ANCHOR_ABSENT
from ethos.adapters.holder_identity import ANCHOR_CHANGED
from ethos.adapters.holder_identity import ANCHOR_HELD
from ethos.adapters.holder_identity import ANCHOR_UNREADABLE
from ethos.adapters.holder_identity import HolderIdentity
from ethos.adapters.holder_identity import ProcessEntry
from ethos.adapters.holder_identity import declared_identity_gap
from ethos.adapters.holder_identity import holder_gaps
from ethos.adapters.holder_identity import holder_identity
from ethos.adapters.holder_identity import identity_anchor_state
from ethos.adapters.holder_identity import identity_basis
from ethos.adapters.holder_identity import identity_lane
from ethos.adapters.holder_identity import identity_refusal
from ethos.adapters.holder_identity import identity_step
from ethos.adapters.holder_identity import minted_binding
from ethos.adapters.holder_identity import names_own_session
from ethos.adapters.holder_identity import native_lineage
from ethos.adapters.holder_identity import self_identity_gaps
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import refuse
from tests.support.lifecycle_cases import OBSERVED_STARTED
from tests.support.lifecycle_cases import observe_session

_MARKER = "CLAUDE_CODE_HOST_SESSION_ID"
_STARTED = OBSERVED_STARTED
_PRIVATE = "ANTHROPIC_AUTH_TOKEN"


def entry(pid: int, parent: int, name: str, **markers: str) -> ProcessEntry:
    return ProcessEntry(pid=pid, parent=parent, started=_STARTED, name=name, markers=dict(markers))


def test_the_nearest_runtime_ancestor_is_the_holder() -> None:
    lineage = {
        100: entry(100, 90, "zsh"),
        90: entry(90, 80, "claude", **{_MARKER: "local_real"}),
        80: entry(80, 1, "disclaimer"),
        1: entry(1, 0, "launchd"),
    }
    identity = holder_identity(100, lineage=lineage)
    assert identity.runtime == "claude"
    assert identity.session_id == "local_real"
    assert identity.control_pid == 90
    assert identity.control_started_at == _STARTED
    assert identity.derived


def test_a_marker_exported_by_an_intermediate_shell_is_not_evidence() -> None:
    lineage = {
        100: entry(100, 90, "zsh", **{_MARKER: "local_forged"}),
        90: entry(90, 80, "claude", **{_MARKER: "local_real"}),
        80: entry(80, 1, "disclaimer"),
    }
    assert holder_identity(100, lineage=lineage).session_id == "local_real"


def test_the_calling_process_own_marker_is_not_evidence() -> None:
    lineage = {
        100: entry(100, 1, "claude", **{_MARKER: "local_forged"}),
        1: entry(1, 0, "launchd"),
    }
    assert not holder_identity(100, lineage=lineage).derived


def test_without_a_runtime_ancestor_there_is_no_identity() -> None:
    lineage = {
        100: entry(100, 90, "zsh"),
        90: entry(90, 80, "sh"),
        80: entry(80, 1, "zsh"),
        1: entry(1, 0, "launchd"),
    }
    assert holder_identity(100, lineage=lineage) == HolderIdentity()
    # An empty table observed nothing at all, which is not the same as a lineage without a runtime.
    assert holder_identity(100, lineage={}) == HolderIdentity(unavailable=True)


def test_a_runtime_without_its_marker_ends_the_walk() -> None:
    lineage = {
        100: entry(100, 90, "zsh"),
        90: entry(90, 85, "claude"),
        85: entry(85, 80, "claude", **{_MARKER: "local_outer"}),
        80: entry(80, 1, "disclaimer"),
    }
    # The nearest runtime is the caller's; a session further up is never borrowed.
    assert holder_identity(100, lineage=lineage) == HolderIdentity(runtime="claude")
    unread = {
        **lineage,
        90: ProcessEntry(pid=90, parent=85, started=_STARTED, name="claude", markers=None),
    }
    assert holder_identity(100, lineage=unread) == HolderIdentity(unavailable=True)


def test_the_identity_basis_names_observation_not_a_label() -> None:
    observed = {
        100: entry(100, 90, "zsh"),
        90: entry(90, 1, "claude", **{_MARKER: "local_real"}),
    }
    assert identity_basis(100, lineage=observed) == "derived"
    assert identity_basis(100, lineage={100: entry(100, 1, "python")}) == "declared"
    assert identity_basis(100, lineage={}) == "unavailable"


def test_a_broken_lineage_is_unavailable() -> None:
    """A missing ancestor, or the caller's own missing entry, hides the runtime it leads to."""
    unavailable = HolderIdentity(unavailable=True)
    assert holder_identity(100, lineage={100: entry(100, 999, "zsh")}) == unavailable
    assert holder_identity(100, lineage={1: entry(1, 0, "launchd")}) == unavailable


def test_a_cyclic_lineage_terminates_without_identity() -> None:
    lineage = {100: entry(100, 101, "zsh"), 101: entry(101, 100, "sh")}
    # A walk that reaches no root observed no runtime: unavailable, not a declared caller.
    assert holder_identity(100, lineage=lineage) == HolderIdentity(unavailable=True)


@pytest.fixture
def observed_session(monkeypatch: pytest.MonkeyPatch) -> None:
    """Put this process below a runtime ancestor that carries a fixed session marker."""
    observe_session(monkeypatch, "local_real")


@pytest.mark.usefixtures("observed_session")
def test_a_minted_binding_names_the_observed_session() -> None:
    binding = minted_binding()
    assert binding is not None
    assert (binding.runtime, binding.session_id) == ("claude", "local_real")
    assert binding.control_pid == 90
    assert binding.control_started_at == _STARTED


def test_a_process_without_an_observed_session_mints_no_binding(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    observe_session(monkeypatch, None)
    assert minted_binding() is None


@pytest.mark.usefixtures("observed_session")
def test_a_ref_naming_another_session_contradicts_the_observed_one() -> None:
    # A ref of another declared runtime names no session of this one, and is refused as that.
    assert declared_identity_gap("agent:codex:session:local_other") == (
        "lease_holder_ref_names_another_runtime:agent:codex:session:local_other"
    )
    # The `agent:claude` form is asserted through self_identity_gaps below.
    # A runtime may name its sessions as the ref's kind as well as its namespace.
    desktop = "claude:desktop:session:local_other"
    assert declared_identity_gap(desktop) == (
        f"lease_holder_ref_contradicts_derived_identity:{desktop}"
    )
    assert declared_identity_gap("claude:desktop:session:local_real") == ""


@pytest.mark.parametrize(
    ("ref", "expected"),
    [
        ("agent:claude:session:local_real", True),
        ("claude:desktop:session:local_real", True),
        ("agent:claude:session:real", False),
        ("agent:claude:thread:local_real", False),
        ("agent:test:case:holder", False),
        ("not-a-ref", False),
    ],
)
def test_only_a_ref_naming_the_derived_session_exactly_is_its_own(ref, expected):
    assert names_own_session(ref, HolderIdentity("claude", "local_real", 90, _STARTED)) is expected
    assert not names_own_session(ref, HolderIdentity())


_HOLDER = "agent:test:case:holder"
_MISMATCH = "lease_holder_mismatch:work/example"
_DERIVED = holder_identity(
    100, lineage={100: entry(100, 90, "zsh"), 90: entry(90, 1, "claude", **{_MARKER: "local_real"})}
)
_UNDERIVED = holder_identity(100, lineage={100: entry(100, 1, "python")})
_BOUND = {"runtime": "claude", "session_id": "local_real"}


@pytest.mark.parametrize(
    ("identity", "actor", "session", "expected"),
    [
        (_UNDERIVED, _HOLDER, None, ()),
        (_UNDERIVED, "agent:test:case:other", None, ("lease_holder_mismatch:work/example",)),
        (_UNDERIVED, "", None, ("lease_holder_mismatch:work/example",)),
        (_DERIVED, _HOLDER, None, ("lease_binding_missing:work/example",)),
        (_DERIVED, _HOLDER, "local_other", ("lease_binding_mismatch:work/example",)),
        (
            _DERIVED,
            "agent:test:case:other",
            "local_other",
            (_MISMATCH, "lease_binding_mismatch:work/example"),
        ),
        (_DERIVED, _HOLDER, "local_real", ()),
    ],
)
def test_a_lease_admits_only_the_holder_its_binding_names(identity, actor, session, expected):
    binding = None if session is None else {"runtime": "claude", "session_id": session}
    lease = {"lane_ref": "work/example", "holder_ref": _HOLDER, "holder_binding": binding}
    assert holder_gaps(lease, actor=actor, identity=identity) == expected


def _codex_lineage() -> dict[int, ProcessEntry]:
    """This process under a Codex runtime that is itself under a Claude session."""
    me = os.getpid()
    return {
        me: entry(me, 90, "zsh"),
        90: entry(90, 85, "codex"),
        85: entry(85, 1, "claude", **{_MARKER: "local_outer"}),
    }


def test_a_codex_caller_under_a_claude_ref_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """Codex names no session, but its runtime is observed: a Claude session's ref is refused."""
    lineage = _codex_lineage()
    monkeypatch.setattr(
        "ethos.adapters.holder_identity.native_lineage", lambda _start=None, **_o: lineage
    )
    claude_ref = "agent:claude:session:local_358ac825"
    gap = f"lease_holder_ref_names_another_runtime:{claude_ref}"
    observed = holder_identity(os.getpid(), lineage=lineage)
    monkeypatch.setenv("ETHOS_ACTOR", claude_ref)
    lease = {"lane_ref": "work/example", "holder_ref": claude_ref, "holder_binding": None}
    assert declared_identity_gap(claude_ref) == gap
    assert self_identity_gaps(claude_ref, "work/example") == (gap,)
    assert holder_gaps(lease, actor=claude_ref, identity=observed) == (gap,)
    assert identity_step(
        (gap,), root=None, branch="work/example", lease=lease, actor=claude_ref, identity=observed
    ) == (
        "the declared ref names another runtime: this command runs under codex; "
        "declare the ref of the session it runs in"
    )
    # Its own runtime's ref is decided on the label, as before, and a detached caller keeps it too.
    own = {**lease, "holder_ref": "agent:codex:session:local_c1"}
    assert declared_identity_gap(own["holder_ref"]) == ""
    assert holder_gaps(own, actor=own["holder_ref"], identity=observed) == ()
    assert holder_gaps(lease, actor=claude_ref, identity=_UNDERIVED) == ()


@pytest.mark.usefixtures("observed_session")
def test_a_derived_caller_under_another_runtimes_ref_is_told_its_own() -> None:
    gap = "lease_holder_ref_names_another_runtime:agent:codex:session:local_x"
    assert declared_identity_gap("agent:codex:session:local_x") == gap
    step = identity_step(
        (gap,), root=None, branch="work/example", lease=_LEASE, actor=_HOLDER, identity=_DERIVED
    )
    assert step == (
        "the declared ref names another runtime: this caller runs under claude; "
        "its own ref is agent:claude:session:local_real"
    )


@pytest.mark.usefixtures("observed_session")
def test_a_mint_acts_only_as_its_declared_and_observed_self(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    other, real = "agent:claude:session:local_other", "agent:claude:session:local_real"
    monkeypatch.setenv("ETHOS_ACTOR", other)
    contradiction = f"lease_holder_ref_contradicts_derived_identity:{other}"
    assert self_identity_gaps(other, "work/example") == (contradiction,)
    assert self_identity_gaps(real, "work/example") == ("lease_holder_mismatch:work/example",)
    monkeypatch.setenv("ETHOS_ACTOR", real)
    assert self_identity_gaps(real, "work/example") == ()


def _darwin_entry_reads(monkeypatch: pytest.MonkeyPatch, rows: dict[int, str]) -> list[str]:
    """Answer the platform's one-entry read per pid; return the pids it was asked for."""
    read: list[str] = []

    def ps_reads(command: tuple[str, ...], **_options: object) -> subprocess.CompletedProcess:
        pid = int(command[-1])
        read.append(command[-1])
        row = rows.get(pid)
        return subprocess.CompletedProcess(
            args=command, returncode=0 if row is not None else 1, stdout=(row or "").encode()
        )

    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(subprocess, "run", ps_reads)
    return read


@pytest.mark.parametrize(
    ("row", "expected"),
    [
        ("", ANCHOR_UNREADABLE),
        (f"{_STARTED} claude", ANCHOR_HELD),
        (f"{_STARTED} codex", ANCHOR_CHANGED),
    ],
)
def test_a_holding_identity_reads_only_its_anchor(
    monkeypatch: pytest.MonkeyPatch, row: str, *, expected: str
) -> None:
    """The guard's check is one process entry: alive, same start and runtime, nothing more."""
    read = _darwin_entry_reads(monkeypatch, {90: row})
    assert identity_anchor_state(HolderIdentity("claude", "local_real", 90, _STARTED)) == expected
    assert read == ["90"]
    # An unbound identity names no anchor; it reads no entry at all.
    assert identity_anchor_state(HolderIdentity()) == ANCHOR_ABSENT
    assert read == ["90"]


def test_a_dead_or_reused_anchor_is_changed(monkeypatch: pytest.MonkeyPatch) -> None:
    """A pid the table does not hold has exited, and a moved start names another process.

    Both are repaired by a restart, so both are `changed` and never `unreadable`.
    """
    read = _darwin_entry_reads(monkeypatch, {90: f"{_STARTED} claude"})
    dead = HolderIdentity("claude", "local_real", 300, _STARTED)
    assert identity_anchor_state(dead) == ANCHOR_CHANGED
    replaced = HolderIdentity("claude", "local_real", 90, "Fri Dec 11 20:55:01 2026")
    assert identity_anchor_state(replaced) == ANCHOR_CHANGED
    assert read == ["300", "90"]


def test_a_declared_identity_contradicts_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    observe_session(monkeypatch, None)
    assert declared_identity_gap("agent:claude:session:local_other") == ""


_TABLE = (
    "  54497   54496 Thu Dec 11 20:55:00 2026 python\n"
    "  54496   54495 Thu Dec 11 20:55:00 2026 claude\n"
    "  54495    7044 Thu Dec 11 20:55:00 2026 disclaimer\n"
    "  7044        1 Thu Dec 11 20:55:00 2026 Claude\n"
)
_NESTED = (
    "  54497   54498 Thu Dec 11 20:55:00 2026 python\n"
    "  54498   54496 Thu Dec 11 20:55:00 2026 codex\n"
    "  54496       1 Thu Dec 11 20:55:00 2026 claude\n"
)
_ENVIRONMENTS = {
    "54496": f"/bin/claude --note note=local_argument {_MARKER}=local_real {_PRIVATE}=secret",
    "54495": f"/app/disclaimer {_MARKER}=local_forged",
    "54480": "(claude)",
}
# `ps -o command=` alone: the arguments with no environment, read to tell an argument from a value.
# The ancestor's arguments here spell another assignment but not the marker, so what it prints
# beside them is the environment's own value.
_ARGUMENTS = {
    "54496": "/bin/claude --note note=local_argument",
    "54495": "/app/disclaimer",
    "54480": "(claude)",
}


def _darwin_reads(
    monkeypatch: pytest.MonkeyPatch,
    table: str,
    *,
    arguments: dict[str, str] | None = None,
) -> list[str]:
    """Answer the table, `ps eww` and `ps -o command=` reads apart; return the pids it read."""
    read: list[str] = []
    observed = _ARGUMENTS if arguments is None else arguments

    def ps_reads(command: tuple[str, ...], **_options: object) -> subprocess.CompletedProcess:
        if command[-2:-1] == ("-p",):
            read.append(command[-1])
            text = (
                _ENVIRONMENTS.get(command[-1], "")
                if "eww" in command
                else observed.get(command[-1], "")
            )
        else:
            text = table
        return subprocess.CompletedProcess(args=command, returncode=0, stdout=text.encode())

    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(os, "getpid", lambda: 54497)
    monkeypatch.setattr(subprocess, "run", ps_reads)
    return read


def test_the_native_reader_reads_only_the_runtime_ancestor_and_its_marker(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    read = _darwin_reads(
        monkeypatch,
        _TABLE,
        arguments={**_ARGUMENTS, "54496": f"/bin/claude --note {_MARKER}=local_argument"},
    )
    entries = native_lineage()
    # The ancestor's command line is read twice, with the environment and on its own, and no other
    # process is read at all: the table carries no environment.
    assert read == ["54496", "54496"]
    # Its own arguments spell the marker, so the environment's value cannot be told from them:
    # the identity is unavailable rather than taken from an argument.
    assert entries[54496].markers is None
    assert holder_identity() == HolderIdentity(unavailable=True)
    assert entries[54495].name == "disclaimer"
    assert entries[54495].markers == {}
    assert entries[7044].markers == {}


def test_a_marker_only_in_the_environment_names_the_session(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An argument that spells nothing leaves the environment's own marker as the evidence."""
    read = _darwin_reads(monkeypatch, _TABLE)
    entries = native_lineage()
    assert read == ["54496", "54496"]
    assert entries[54496].markers == {_MARKER: "local_real"}
    assert holder_identity().session_id == "local_real"


_UNREAD = (
    "  54497   54490 Thu Dec 11 20:55:00 2026 python\n"
    "  54490   54496 Thu Dec 11 20:55:00 2026 claude\n"
    "  54496       1 Thu Dec 11 20:55:00 2026 claude\n"
)
_HIDDEN = (
    "  54497   54480 Thu Dec 11 20:55:00 2026 python\n"
    "  54480       1 Thu Dec 11 20:55:00 2026 claude\n"
)
_SPACED = (
    "  54497   54499 Thu Dec 11 20:55:00 2026 python\n"
    "  54499   54496 Thu Dec 11 20:55:00 2026 Code Helper (Plu\n"
    "  54496       1 Thu Dec 11 20:55:00 2026 claude\n"
)


@pytest.mark.parametrize(("table", "runtime"), [(_UNREAD, 54490), (_HIDDEN, 54480)])
def test_a_runtime_whose_environment_is_not_read_is_unavailable_not_its_parents(
    monkeypatch: pytest.MonkeyPatch, table: str, runtime: int
) -> None:
    """A runtime whose environment was not read never borrows its parent's marker.

    It printed nothing (it exited, or `ps` failed), or only its accounting name in parentheses,
    which `ps` prints when it may not read the environment.
    """
    read = _darwin_reads(monkeypatch, table)
    assert native_lineage()[runtime].markers is None
    assert holder_identity() == HolderIdentity(unavailable=True)
    assert set(read) == {str(runtime)}


def test_an_accounting_name_with_spaces_stays_in_the_chain(monkeypatch: pytest.MonkeyPatch) -> None:
    _darwin_reads(monkeypatch, _SPACED)
    assert native_lineage()[54499].name == "Code Helper (Plu"
    assert holder_identity().session_id == "local_real"


def test_a_runtime_without_a_declared_marker_ends_the_walk(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lineage = {
        100: entry(100, 90, "zsh"),
        90: entry(90, 85, "codex"),
        85: entry(85, 1, "claude", **{_MARKER: "local_outer"}),
    }
    # A Codex session nested in a Claude one is Codex's caller, not Claude's.
    observed = holder_identity(100, lineage=lineage)
    assert (observed.derived, observed.runtime) == (False, "codex")
    assert identity_basis(100, lineage=lineage) == "declared"
    read = _darwin_reads(monkeypatch, _NESTED)
    assert not holder_identity().derived
    assert read == []


def test_a_bound_lease_is_refused_while_the_table_cannot_be_read(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "ethos.adapters.holder_identity.native_lineage", lambda _start=None, **_options: {}
    )
    bound = {"lane_ref": "work/example", "holder_ref": _HOLDER, "holder_binding": _BOUND}
    assert holder_gaps(bound, actor=_HOLDER) == ("lease_identity_unavailable:work/example",)
    # An unbound Lease never relied on the reader, and an identity the caller supplies was read.
    assert holder_gaps({**bound, "holder_binding": None}, actor=_HOLDER) == ()
    assert holder_gaps(bound, actor=_HOLDER, identity=_UNDERIVED) == ()


def test_an_unreadable_binding_row_refuses_as_bound_and_names_no_session() -> None:
    lease = {"lane_ref": "work/example", "holder_ref": _HOLDER, "holder_binding_unreadable": True}
    unavailable = HolderIdentity(unavailable=True)
    assert holder_gaps(lease, actor=_HOLDER, identity=unavailable) == (
        "lease_identity_unavailable:work/example",
    )
    assert holder_gaps(lease, actor=_HOLDER, identity=_DERIVED) == (
        "lease_binding_unreadable:work/example",
    )
    # A declared caller is admitted on its label, as on any bound Lease (design D6).
    assert holder_gaps(lease, actor=_HOLDER, identity=_UNDERIVED) == ()


@pytest.mark.parametrize(
    ("gaps", "expected"),
    [
        ((_MISMATCH,), [_MISMATCH]),
        ((_MISMATCH, "lease_generation_stale:work/example"), [_MISMATCH, "effect_failed"]),
        (("lease_generation_stale:work/example",), ["effect_failed"]),
    ],
)
def test_a_refusal_keeps_its_identity_gaps_beside_its_own_code(gaps, expected) -> None:
    with pytest.raises(OutcomeError) as caught:
        refuse(*gaps)
    assert identity_refusal(caught.value, otherwise="effect_failed") == expected


def test_the_lane_of_an_identity_refusal_comes_from_a_lane_gap() -> None:
    contradiction = "lease_holder_ref_contradicts_derived_identity:agent:claude:session:local_x"
    assert identity_lane((contradiction, "lease_binding_missing:work/example")) == "work/example"
    assert identity_lane((contradiction,)) == ""


_OWN = "agent:claude:session:local_real"
_LEASE = {"generation": 3, "expires_at": "2026-12-13T00:00:00Z", "holder_ref": _OWN}


@pytest.mark.parametrize(
    ("gaps", "holder", "expected"),
    [
        ((), _OWN, ""),
        (
            ("lease_identity_unavailable:work/example",),
            _OWN,
            (
                "the caller's own identity cannot be read from this process: run the command "
                "from the session whose marker this install reads, then retry"
            ),
        ),
        (
            ("lease_holder_ref_contradicts_derived_identity:agent:claude:session:local_other",),
            _OWN,
            (
                "the declared ref names another session: this caller's own ref is "
                "agent:claude:session:local_real"
            ),
        ),
        (
            ("lease_holder_ref_names_another_runtime:agent:codex:session:local_x",),
            _OWN,
            (
                "the declared ref names another runtime: this caller runs under claude; "
                "its own ref is agent:claude:session:local_real"
            ),
        ),
        (("lease_binding_mismatch:work/example",), _OWN, TAKEOVER_STEP),
        (("lease_binding_missing:work/example",), _HOLDER, TAKEOVER_STEP),
        (("lease_binding_missing:work/example",), _OWN, "rebind"),
        (("lease_binding_unreadable:work/example",), _OWN, "rebind"),
        (("lease_binding_unreadable:work/example",), _HOLDER, BINDING_UNREADABLE_STEP),
        ((_MISMATCH, "lease_binding_mismatch:work/example"), _OWN, "handoff"),
    ],
)
def test_one_step_resolves_each_identity_refusal(tmp_path, gaps, holder, expected):
    lease = {**_LEASE, "holder_ref": holder}
    named = {
        "rebind": rebind_step(tmp_path, "work/example", lease),
        "handoff": handoff_step(tmp_path, "work/example", lease, _HOLDER),
    }
    options = {"branch": "work/example", "lease": lease, "actor": _HOLDER, "identity": _DERIVED}
    step = identity_step(gaps, root=tmp_path, **options)
    assert step == named.get(expected, expected)
    assert bool(step) is bool(expected)
    # Without a lane root no handoff can be named, and a rebind runs in the lane itself.
    rootless = {"rebind": rebind_step(None, "work/example", lease), "handoff": ""}
    assert identity_step(gaps, root=None, **options) == rootless.get(expected, step)


def test_a_contradiction_without_a_derived_ref_asks_for_the_running_session() -> None:
    gap = "lease_holder_ref_contradicts_derived_identity:agent:claude:session:local_other"
    lease = {**_LEASE, "holder_ref": _OWN}
    step = identity_step(
        (gap,),
        root=None,
        branch="work/example",
        lease=lease,
        actor=_HOLDER,
        identity=_UNDERIVED,
    )
    assert step == (
        "the declared ref names another session: declare the ref of the session this command "
        "runs in"
    )


def test_a_session_marker_a_ref_cannot_hold_names_no_step_of_its_own(tmp_path) -> None:
    gap = "lease_holder_ref_contradicts_derived_identity:agent:claude:session:local_other"
    lease = {**_LEASE, "holder_ref": _OWN}
    unwritable = HolderIdentity(runtime="claude", session_id="local:a")
    options = {
        "branch": "work/example",
        "lease": lease,
        "actor": _HOLDER,
        "identity": unwritable,
    }
    # This caller can be neither a holder nor a takeover target, so no command of its own can
    # succeed; it reads the lane's status instead.
    assert identity_step((gap,), root=None, **options) == ""
    assert identity_step((gap,), root=tmp_path, **options) == ""


@pytest.mark.skipif(
    not (sys.platform == "darwin" or sys.platform.startswith("linux")),
    reason="the native process table is read on darwin and linux",
)
def test_an_exported_marker_does_not_change_the_derived_identity() -> None:
    script = (
        "from ethos.adapters.holder_identity import holder_identity;"
        " print(holder_identity().session_id)"
    )
    completed = subprocess.run(
        [sys.executable, "-c", script],
        env={**os.environ, _MARKER: "local_forged"},
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stdout.strip() != "local_forged"


@pytest.mark.skipif(
    not (sys.platform == "darwin" or sys.platform.startswith("linux")),
    reason="the native process table is read on darwin and linux",
)
def test_the_native_lineage_contains_this_process() -> None:
    assert os.getpid() in native_lineage()
