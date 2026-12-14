"""Each platform's own process table, read through the public identity functions.

The walk itself is tested over the macOS table in `test_holder_identity.py`; here the Linux table
is a tree of its own, and the single-process probe that keeps an identity is answered by a fake
`ps`.
"""

import os
import subprocess
import sys

import pytest

from ethos.adapters.holder_identity import ANCHOR_ABSENT
from ethos.adapters.holder_identity import ANCHOR_CHANGED
from ethos.adapters.holder_identity import ANCHOR_HELD
from ethos.adapters.holder_identity import ANCHOR_UNREADABLE
from ethos.adapters.holder_identity import HolderIdentity
from ethos.adapters.holder_identity import holder_identity
from ethos.adapters.holder_identity import identity_anchor_state
from ethos.adapters.holder_identity import native_lineage

_MARKER = "CLAUDE_CODE_HOST_SESSION_ID"
# `ps -o lstart=` prints the date's own weekday, so the fixture keeps a real calendar date.
_STARTED = "Fri Dec 11 20:55:00 2026"


def _process(proc, pid: int, parent: int, name: str, environ: bytes | None = None) -> None:
    """Write one process as Linux shows it: its start time is the 20th field after its name."""
    directory = proc / str(pid)
    directory.mkdir()
    fields = ["S", str(parent), *["0"] * 17, f"{pid}00", "0"]
    (directory / "stat").write_text(f"{pid} ({name}) {' '.join(fields)}\n", encoding="utf-8")
    (directory / "comm").write_text(f"{name}\n", encoding="utf-8")
    if environ is not None:
        (directory / "environ").write_bytes(environ)


@pytest.mark.parametrize(
    ("environ", "expected"),
    [
        (
            f"PATH=/bin\0{_MARKER}=local_linux\0".encode(),
            HolderIdentity("claude", "local_linux", 90, "9000"),
        ),
        (None, HolderIdentity(unavailable=True)),
    ],
)
def test_the_linux_table_names_the_runtime_session_and_keeps_its_anchor(
    tmp_path, monkeypatch: pytest.MonkeyPatch, environ, expected
) -> None:
    """Only the runtime's own environment is read; an entry that is not a process is skipped."""
    _process(tmp_path, 1, 0, "init")
    _process(tmp_path, 90, 1, "claude", environ)
    _process(tmp_path, 100, 90, "python3", f"{_MARKER}=local_forged\0".encode())
    (tmp_path / "self").mkdir()
    (tmp_path / "200").mkdir()
    (tmp_path / "200" / "stat").write_text("200 (short) S 1\n", encoding="utf-8")
    (tmp_path / "200" / "comm").write_text("short\n", encoding="utf-8")
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(os, "getpid", lambda: 100)

    assert sorted(native_lineage(proc_root=tmp_path)) == [1, 90, 100]
    lineage = native_lineage(proc_root=tmp_path)
    assert lineage[100].markers == {}
    # The fake tree is the table the default wiring reads, so the walk itself is exercised.
    assert holder_identity(proc_root=tmp_path) == expected
    assert (
        identity_anchor_state(
            HolderIdentity("claude", "local_linux", 90, "9000"), proc_root=tmp_path
        )
        == ANCHOR_HELD
    )
    assert (
        identity_anchor_state(
            HolderIdentity("claude", "local_linux", 90, "9001"), proc_root=tmp_path
        )
        == ANCHOR_CHANGED
    )
    assert (
        identity_anchor_state(
            HolderIdentity("claude", "local_linux", 300, "30000"), proc_root=tmp_path
        )
        == ANCHOR_CHANGED
    )


def test_an_anchor_is_told_apart_from_a_read_that_failed(tmp_path, monkeypatch) -> None:
    """Four states: held, changed, unreadable, and a declared identity that has no anchor.

    A pid the table was read and does not hold is a dead anchor, which a restart repairs, so it
    is `changed`. Only a table or entry that could not be read is `unreadable`. A declared
    identity holds on its label alone, as admission records it, and one whose read failed is
    not declared: it is unreadable.
    """
    _process(tmp_path, 1, 0, "init")
    _process(tmp_path, 90, 1, "claude", f"{_MARKER}=local_linux\0".encode())
    monkeypatch.setattr(sys, "platform", "linux")

    held = HolderIdentity("claude", "local_linux", 90, "9000")
    assert identity_anchor_state(held, proc_root=tmp_path) == ANCHOR_HELD
    changed = HolderIdentity("claude", "local_linux", 90, "9001")
    assert identity_anchor_state(changed, proc_root=tmp_path) == ANCHOR_CHANGED
    reused = HolderIdentity("codex", "local_linux", 90, "9000")
    assert identity_anchor_state(reused, proc_root=tmp_path) == ANCHOR_CHANGED
    dead = HolderIdentity("claude", "local_linux", 300, "30000")
    assert identity_anchor_state(dead, proc_root=tmp_path) == ANCHOR_CHANGED
    # A pid the table lists but whose entry cannot be read is a failed read, not a dead anchor.
    (tmp_path / "400").mkdir()
    unread = HolderIdentity("claude", "local_linux", 400, "40000")
    assert identity_anchor_state(unread, proc_root=tmp_path) == ANCHOR_UNREADABLE
    (tmp_path / "500").mkdir()
    (tmp_path / "500" / "stat").write_text("500 (short) S 1\n", encoding="utf-8")
    (tmp_path / "500" / "comm").write_text("short\n", encoding="utf-8")
    truncated = HolderIdentity("claude", "local_linux", 500, "50000")
    assert identity_anchor_state(truncated, proc_root=tmp_path) == ANCHOR_UNREADABLE
    # A field the reader cannot parse is a read it cannot complete, not a missing process.
    (tmp_path / "600").mkdir()
    (tmp_path / "600" / "stat").write_text(
        "600 (bad) S x 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20\n", encoding="utf-8"
    )
    (tmp_path / "600" / "comm").write_text("bad\n", encoding="utf-8")
    malformed = HolderIdentity("claude", "local_linux", 600, "60000")
    assert identity_anchor_state(malformed, proc_root=tmp_path) == ANCHOR_UNREADABLE
    declared = HolderIdentity()
    assert identity_anchor_state(declared, proc_root=tmp_path) == ANCHOR_ABSENT
    # A read that failed at bind is not a declared caller, so no anchor state admits it.
    unavailable = HolderIdentity(unavailable=True)
    assert identity_anchor_state(unavailable, proc_root=tmp_path) == ANCHOR_UNREADABLE


@pytest.mark.parametrize(
    ("answer", "returncode", "state"),
    [
        (f"{_STARTED} claude\n", 0, ANCHOR_HELD),
        (f"{_STARTED} codex\n", 0, ANCHOR_CHANGED),
        # `ps` ran and found no such pid: a dead anchor, which a restart repairs.
        ("", 1, ANCHOR_CHANGED),
        # `ps` killed by a signal did not answer the question.
        ("", -9, ANCHOR_UNREADABLE),
        # A `ps` that failed for any other reason names no process either: the read failed.
        ("", 2, ANCHOR_UNREADABLE),
        # `ps` ran and printed nothing for a pid it should have shown: the read failed.
        ("", 0, ANCHOR_UNREADABLE),
        (OSError("ps"), 0, ANCHOR_UNREADABLE),
    ],
)
def test_the_macos_probe_tells_a_dead_anchor_from_a_failed_read(
    monkeypatch: pytest.MonkeyPatch, answer, returncode, state
) -> None:
    """One `ps` read of the anchor: same start and runtime, or the identity no longer holds.

    The return code separates the two ways `ps` prints no row: a pid it looked for and did not
    find, and a read that failed.
    """

    def ps(command: tuple[str, ...], **_options: object) -> subprocess.CompletedProcess:
        assert command[-2:] == ("-p", "90")
        if isinstance(answer, OSError):
            raise answer
        return subprocess.CompletedProcess(
            args=command, returncode=returncode, stdout=answer.encode()
        )

    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(subprocess, "run", ps)
    identity = HolderIdentity("claude", "local_real", 90, _STARTED)
    assert identity_anchor_state(identity) == state


@pytest.mark.parametrize("answer", ["  PID  PPID STARTED COMM\n", OSError("ps")])
def test_a_macos_table_that_cannot_be_read_has_no_process(
    monkeypatch: pytest.MonkeyPatch, answer
) -> None:
    """A header alone, or a `ps` that cannot run, leaves no table: unavailable, not declared."""

    def ps(command: tuple[str, ...], **_options: object) -> subprocess.CompletedProcess:
        if isinstance(answer, OSError):
            raise answer
        return subprocess.CompletedProcess(args=command, returncode=0, stdout=answer.encode())

    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(subprocess, "run", ps)
    assert native_lineage() == {}
    assert holder_identity() == HolderIdentity(unavailable=True)


@pytest.mark.parametrize("platform", ["linux", "win32"])
def test_a_missing_process_table_is_unavailable(
    tmp_path, monkeypatch: pytest.MonkeyPatch, platform: str
) -> None:
    """No `/proc` on Linux, or a platform without a table: no identity, and none that holds."""
    absent = tmp_path / "absent"
    monkeypatch.setattr(sys, "platform", platform)
    assert native_lineage(proc_root=absent) == {}
    assert holder_identity(proc_root=absent) == HolderIdentity(unavailable=True)
    anchored = HolderIdentity("claude", "local_real", 90, _STARTED)
    assert identity_anchor_state(anchored, proc_root=absent) == ANCHOR_UNREADABLE
