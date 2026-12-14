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
from ethos.adapters.holder_identity import identity_holds
from ethos.adapters.holder_identity import native_lineage

_MARKER = "CLAUDE_CODE_HOST_SESSION_ID"
_STARTED = "Thu Dec 11 20:55:00 2026"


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
    assert holder_identity(lineage=lineage) == expected
    assert identity_holds(HolderIdentity("claude", "local_linux", 90, "9000"), proc_root=tmp_path)
    assert not identity_holds(
        HolderIdentity("claude", "local_linux", 90, "9001"), proc_root=tmp_path
    )
    assert not identity_holds(
        HolderIdentity("claude", "local_linux", 300, "30000"), proc_root=tmp_path
    )


def test_an_anchor_is_told_apart_from_a_read_that_failed(tmp_path, monkeypatch) -> None:
    """Four states: held, changed, unreadable, and a declared identity that has no anchor.

    Only a changed anchor is repaired by a restart, so the state is kept apart from the read
    that failed; a declared identity holds on its label alone, as admission records it.
    """
    _process(tmp_path, 1, 0, "init")
    _process(tmp_path, 90, 1, "claude", f"{_MARKER}=local_linux\0".encode())
    monkeypatch.setattr(sys, "platform", "linux")

    held = HolderIdentity("claude", "local_linux", 90, "9000")
    assert identity_anchor_state(held, proc_root=tmp_path) == ANCHOR_HELD
    assert identity_holds(held, proc_root=tmp_path)
    changed = HolderIdentity("claude", "local_linux", 90, "9001")
    assert identity_anchor_state(changed, proc_root=tmp_path) == ANCHOR_CHANGED
    assert not identity_holds(changed, proc_root=tmp_path)
    reused = HolderIdentity("codex", "local_linux", 90, "9000")
    assert identity_anchor_state(reused, proc_root=tmp_path) == ANCHOR_CHANGED
    unread = HolderIdentity("claude", "local_linux", 300, "30000")
    assert identity_anchor_state(unread, proc_root=tmp_path) == ANCHOR_UNREADABLE
    assert not identity_holds(unread, proc_root=tmp_path)
    declared = HolderIdentity()
    assert identity_anchor_state(declared, proc_root=tmp_path) == ANCHOR_ABSENT
    assert identity_holds(declared, proc_root=tmp_path)


@pytest.mark.parametrize(
    ("answer", "holds"),
    [
        (f"{_STARTED} claude\n", True),
        (f"{_STARTED} codex\n", False),
        ("", False),
        (OSError("ps"), False),
    ],
)
def test_the_macos_probe_keeps_an_identity_only_while_its_anchor_lives(
    monkeypatch: pytest.MonkeyPatch, answer, holds
) -> None:
    """One `ps` read of the anchor: same start and runtime, or the identity no longer holds."""

    def ps(command: tuple[str, ...], **_options: object) -> subprocess.CompletedProcess:
        assert command[-2:] == ("-p", "90")
        if isinstance(answer, OSError):
            raise answer
        return subprocess.CompletedProcess(args=command, returncode=0, stdout=answer.encode())

    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(subprocess, "run", ps)
    assert identity_holds(HolderIdentity("claude", "local_real", 90, _STARTED)) is holds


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
    assert holder_identity(lineage=native_lineage(proc_root=absent)) == HolderIdentity(
        unavailable=True
    )
    anchored = HolderIdentity("claude", "local_real", 90, _STARTED)
    assert not identity_holds(anchored, proc_root=absent)
