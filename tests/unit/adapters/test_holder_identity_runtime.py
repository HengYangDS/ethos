"""A holder ref names a runtime; an observed caller acts only under the runtime it runs under."""

import os
import shlex
from typing import TYPE_CHECKING

from ethos.adapters.holder_identity import AGENT_RUNTIMES
from ethos.adapters.holder_identity import RUNTIME_MARKERS
from ethos.adapters.holder_identity import SESSION_MARKERS
from ethos.adapters.holder_identity import HolderIdentity
from ethos.adapters.holder_identity import ProcessEntry
from ethos.adapters.holder_identity import declared_identity_gap
from ethos.adapters.holder_identity import holder_gaps
from ethos.adapters.holder_identity import holder_identity
from ethos.adapters.holder_identity import identity_step
from ethos.adapters.holder_identity import self_identity_gaps
from tests.support.lifecycle_cases import OBSERVED_STARTED
from tests.support.lifecycle_cases import observe_session

if TYPE_CHECKING:
    import pathlib

    import pytest

_MARKER = "CLAUDE_CODE_HOST_SESSION_ID"
_OWN = "agent:claude:session:local_real"
_LEASE = {"generation": 3, "expires_at": "2026-12-13T00:00:00Z", "holder_ref": _OWN}
_DERIVED = HolderIdentity("claude", "local_real", 90, OBSERVED_STARTED)
_UNDERIVED = HolderIdentity()


def _entry(pid: int, parent: int, name: str, **markers: str) -> ProcessEntry:
    return ProcessEntry(
        pid=pid,
        parent=parent,
        started=OBSERVED_STARTED,
        name=name,
        markers=dict(markers),
    )


def _codex_lineage() -> dict[int, ProcessEntry]:
    """This process under a Codex runtime that is itself under a Claude session."""
    me = os.getpid()
    return {
        me: _entry(me, 90, "zsh"),
        90: _entry(90, 85, "codex"),
        85: _entry(85, 1, "claude", **{_MARKER: "local_outer"}),
    }


def test_the_runtime_sets_are_derived_from_one_table() -> None:
    """Adding a runtime is one row: both derived sets follow the declared table."""
    assert frozenset(RUNTIME_MARKERS) == AGENT_RUNTIMES
    assert {name: var for name, var in RUNTIME_MARKERS.items() if var} == SESSION_MARKERS


def test_a_codex_caller_under_a_claude_ref_is_refused(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Codex names no session, but its runtime is observed: a Claude session's ref is refused."""
    lineage = _codex_lineage()
    monkeypatch.setattr(
        "ethos.adapters.holder_identity.native_lineage",
        lambda _start=None, **_o: lineage,
    )
    claude_ref = "agent:claude:session:local_358ac825"
    gap = f"lease_holder_ref_names_another_runtime:{claude_ref}"
    observed = holder_identity(os.getpid(), lineage=lineage)
    monkeypatch.setenv("ETHOS_ACTOR", claude_ref)
    lease = {
        "lane_ref": "work/example",
        "holder_ref": claude_ref,
        "holder_binding": None,
    }
    assert declared_identity_gap(claude_ref) == gap
    assert self_identity_gaps(claude_ref, "work/example") == (gap,)
    assert holder_gaps(lease, actor=claude_ref, identity=observed) == (gap,)
    assert identity_step(
        (gap,),
        root=None,
        branch="work/example",
        lease=lease,
        actor=claude_ref,
        identity=observed,
    ) == (
        "the declared ref names another runtime: this command runs under codex; "
        "declare the ref of the session it runs in"
    )
    # Its own runtime's ref is decided on the label, as before, and a detached caller keeps it too.
    own = {**lease, "holder_ref": "agent:codex:session:local_c1"}
    assert declared_identity_gap(own["holder_ref"]) == ""
    assert holder_gaps(own, actor=own["holder_ref"], identity=observed) == ()
    assert holder_gaps(lease, actor=claude_ref, identity=_UNDERIVED) == ()


def test_a_codex_caller_with_its_own_ref_on_a_claude_lane_gets_the_handoff(
    tmp_path: pathlib.Path,
) -> None:
    """A foreign holder gets the mismatch and its handoff, not the stored ref's runtime."""
    observed = HolderIdentity("codex", "", 90, OBSERVED_STARTED)
    own = "agent:codex:session:local_c1"
    lease = {**_LEASE, "lane_ref": "work/example"}
    gap = "lease_holder_mismatch:work/example"
    assert holder_gaps(lease, actor=own, identity=observed) == (gap,)
    expected = shlex.join(
        (
            "ethos",
            "lane",
            "handoff",
            "transfer",
            "--generation",
            "3",
            "--expires-at",
            "2026-12-13T00:00:00Z",
            "--branch",
            "work/example",
            "--holder-ref",
            _OWN,
            "--target-holder-ref",
            own,
            "--root",
            tmp_path.resolve().as_posix(),
            "--json",
        )
    )
    assert identity_step(
        (gap,), root=tmp_path, branch="work/example", lease=lease, actor=own, identity=observed
    ) == (expected)


def test_a_derived_caller_under_another_runtimes_ref_is_told_its_own(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    observe_session(monkeypatch, "local_real")
    gap = "lease_holder_ref_names_another_runtime:agent:codex:session:local_x"
    assert declared_identity_gap("agent:codex:session:local_x") == gap
    step = identity_step(
        (gap,),
        root=None,
        branch="work/example",
        lease=_LEASE,
        actor="agent:test:case:holder",
        identity=_DERIVED,
    )
    assert step == (
        "the declared ref names another runtime: this caller runs under claude; "
        "its own ref is agent:claude:session:local_real"
    )


def test_a_test_label_is_refused_like_any_other_runtime_name(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A label naming a runtime nobody declared is still another runtime under an observed one."""
    observe_session(monkeypatch, "local_real")
    label = "agent:test:case:holder"
    gap = f"lease_holder_ref_names_another_runtime:{label}"
    assert declared_identity_gap(label) == gap
    assert declared_identity_gap("agent:claude:case:holder") == ""
    assert declared_identity_gap("claude:desktop:session:local_real") == ""
    bound = {**_LEASE, "lane_ref": "work/example", "holder_ref": label}
    bound |= {"holder_binding": {"runtime": "claude", "session_id": "local_real"}}
    assert holder_gaps(bound, actor=label) == (gap,)
