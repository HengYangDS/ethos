"""The holder identity derives from a runtime ancestor, never from what the caller declares."""

import os
import subprocess
import sys

import pytest

from ethos.adapters.holder_identity import ProcessEntry
from ethos.adapters.holder_identity import declared_identity_gap
from ethos.adapters.holder_identity import holder_identity
from ethos.adapters.holder_identity import identity_basis
from ethos.adapters.holder_identity import minted_binding
from ethos.adapters.holder_identity import native_lineage

_MARKER = "CLAUDE_CODE_HOST_SESSION_ID"
_STARTED = "Thu Dec 11 20:55:00 2026"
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
        100: entry(100, 1, "python", **{_MARKER: "local_forged"}),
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
    assert holder_identity(100, lineage=lineage) == holder_identity(-1, lineage={})


def test_a_runtime_without_its_marker_is_skipped() -> None:
    lineage = {
        100: entry(100, 90, "zsh"),
        90: entry(90, 85, "claude"),
        85: entry(85, 80, "claude", **{_MARKER: "local_outer"}),
        80: entry(80, 1, "disclaimer"),
    }
    assert holder_identity(100, lineage=lineage).session_id == "local_outer"


def test_the_identity_basis_names_observation_not_a_label() -> None:
    observed = {
        100: entry(100, 90, "zsh"),
        90: entry(90, 1, "claude", **{_MARKER: "local_real"}),
    }
    assert identity_basis(100, lineage=observed) == "derived"
    assert identity_basis(100, lineage={100: entry(100, 1, "python")}) == "declared"
    assert identity_basis(100, lineage={}) == "unavailable"


def test_a_broken_lineage_derives_nothing() -> None:
    assert not holder_identity(100, lineage={100: entry(100, 999, "zsh")}).derived


def test_a_cyclic_lineage_terminates_without_identity() -> None:
    lineage = {100: entry(100, 101, "zsh"), 101: entry(101, 100, "claude")}
    assert not holder_identity(100, lineage=lineage).derived


@pytest.fixture
def observed_session(monkeypatch: pytest.MonkeyPatch) -> None:
    """Put this process below a runtime ancestor that carries a fixed session marker."""
    lineage = {
        os.getpid(): entry(os.getpid(), 90, "zsh"),
        90: entry(90, 1, "claude", **{_MARKER: "local_real"}),
    }
    monkeypatch.setattr("ethos.adapters.holder_identity.native_lineage", lambda: lineage)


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
    monkeypatch.setattr(
        "ethos.adapters.holder_identity.native_lineage",
        lambda: {os.getpid(): entry(os.getpid(), 1, "python")},
    )
    assert minted_binding() is None


@pytest.mark.usefixtures("observed_session")
def test_a_ref_naming_another_session_contradicts_the_observed_one() -> None:
    assert declared_identity_gap("agent:claude:session:local_real") == ""
    other = declared_identity_gap("agent:claude:session:local_other")
    assert other == (
        "lease_holder_ref_contradicts_derived_identity:agent:claude:session:local_other"
    )
    assert declared_identity_gap("agent:codex:session:local_other") == ""


def test_a_declared_identity_contradicts_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("ethos.adapters.holder_identity.native_lineage", dict)
    assert declared_identity_gap("agent:claude:session:local_other") == ""


def test_the_native_reader_parses_padded_columns_and_keeps_only_the_marker(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    text = (
        "  54496   54495 Thu Dec 11 20:55:00 2026 claude          /bin/claude"
        f" {_MARKER}=local_real {_PRIVATE}=secret\n"
        "  54495    7044 Thu Dec 11 20:55:00 2026 disclaimer      /app/disclaimer"
        f" {_MARKER}=local_forged\n"
        "  7044        1 Thu Dec 11 20:55:00 2026 Claude          /app/Claude\n"
    )

    def ps_reads(_command: list[str], **_options: object) -> subprocess.CompletedProcess:
        return subprocess.CompletedProcess(
            args=["ps"], returncode=0, stdout=text.encode(), stderr=b""
        )

    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(subprocess, "run", ps_reads)
    entries = native_lineage()
    assert entries[54496].markers == {_MARKER: "local_real"}
    assert entries[54495].name == "disclaimer"
    assert entries[54495].markers == {}
    assert entries[7044].markers == {}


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
