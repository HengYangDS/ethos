"""Preserve Git process failures and drain timed-out native descendants."""

import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

import ethos.adapters.process as process_adapter
import ethos.adapters.repo.git as git_adapter
import ethos.adapters.repo.git_remote as git_remote
from ethos.adapters.admission.current.resolution import resolve_current_resolution
from ethos.repository.paradigm.parameters import seconds
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.unit.admission.current.support import HEAD
from tests.unit.admission.current.support import ROOT
from tests.unit.admission.current.support import authority


def test_git_execution_rejects_observation_overrides_and_spawn_failures(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    with pytest.raises(ValueError, match="git_observation_environment_override_forbidden"):
        git_adapter.run_git(repo, "status", observation=True, env={"PATH": "/tmp"})

    executable = Path(git_adapter.git_executable({"PATH": str(Path("/usr/bin"))}))
    monkeypatch.setattr(git_adapter.shutil, "which", lambda *_args, **_kwargs: str(tmp_path))
    with pytest.raises(git_adapter.GitExecutionError) as invalid:
        git_adapter.git_executable({"PATH": executable.parent.as_posix()})
    assert (invalid.value.code, invalid.value.reason) == (
        "git_executable_unavailable",
        "resolved_executable_invalid",
    )
    monkeypatch.setattr(
        git_adapter.shutil, "which", lambda *_args, **_kwargs: executable.as_posix()
    )

    def reject_process(
        root: Path, command: tuple[str, ...], **_kwargs: object
    ) -> subprocess.CompletedProcess[str]:
        raise process_adapter.ProcessExecutionError(
            process_adapter.PROCESS_CREATION_FAILED,
            reason="operating_system_rejected_process_creation",
            command=command,
            cwd=root.resolve().as_posix(),
            cause="OSError: spawn rejected",
        )

    monkeypatch.setattr(process_adapter, "run_command", reject_process)
    with pytest.raises(git_adapter.GitExecutionError) as spawn:
        git_adapter.run_git(repo, "status")
    assert (spawn.value.code, spawn.value.reason, spawn.value.command, spawn.value.cwd) == (
        "git_process_spawn_failed",
        "operating_system_rejected_process_creation",
        (executable.as_posix(), "status"),
        repo.resolve().as_posix(),
    )
    assert spawn.value.cause == "OSError: spawn rejected"


def test_git_command_and_remote_failures_preserve_stable_surfaces(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    git(repo, "remote", "add", "origin", "ssh://example.invalid/repo.git")
    baseline = git_remote.remote_availability_not_probed(repo, "origin")
    assert baseline["state"] == "not_probed"

    monkeypatch.setattr(git_remote, "remote_availability_not_probed", lambda *_args: baseline)
    monkeypatch.setattr(
        process_adapter,
        "run_command",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(
            subprocess.TimeoutExpired(("git", "ls-remote"), 0.01)
        ),
    )
    timed_out = git_remote.remote_availability(repo, "origin", timeout_seconds=0.01)
    assert (timed_out["state"], timed_out["reason"]) == ("unavailable", "timeout")


@pytest.mark.parametrize(("returncode", "state"), [(0, "available"), (23, "unavailable")])
def test_remote_availability_classifies_git_exit_status(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, returncode: int, state: str
) -> None:
    repo = init_git_repo(tmp_path / str(returncode))
    git(repo, "remote", "add", "origin", "ssh://example.invalid/repo.git")
    baseline = git_remote.remote_availability_not_probed(repo, "origin")
    monkeypatch.setattr(git_remote, "remote_availability_not_probed", lambda *_args: baseline)
    monkeypatch.setattr(
        process_adapter,
        "run_command",
        lambda *_args, **_kwargs: subprocess.CompletedProcess(
            ("git", "ls-remote"), returncode, "", "remote rejected"
        ),
    )

    observed = git_remote.remote_availability(repo, "origin")

    assert observed["state"] == state
    assert observed["available"] is (returncode == 0)
    if returncode:
        assert (observed["exit_code"], observed["reason"]) == (23, "ls_remote_failed")


def test_a_signalled_remote_probe_is_no_availability_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    git(repo, "remote", "add", "origin", "ssh://example.invalid/repo.git")
    baseline = git_remote.remote_availability_not_probed(repo, "origin")
    assert baseline["state"] == "not_probed"
    monkeypatch.setattr(git_remote, "remote_availability_not_probed", lambda *_args: baseline)
    monkeypatch.setattr(
        process_adapter, "run_command", _signalled_command(-6, "", "Assertion failed")
    )
    with pytest.raises(git_adapter.GitExecutionError, match="git_process_signaled") as failure:
        git_remote.remote_availability(repo, "origin")
    assert failure.value.outcome.verdict == "unknown"
    assert "ls-remote" in failure.value.command


def test_a_signalled_git_while_loading_committed_intent_propagates(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A signalled Git is no intent answer; its code and verdict reach the caller."""
    monkeypatch.setattr(
        process_adapter, "run_command", _signalled_command(-6, "", "Assertion failed")
    )
    with pytest.raises(git_adapter.GitExecutionError, match="git_process_signaled") as failure:
        resolve_current_resolution(
            ROOT,
            status={"role": "work_lane", "head": HEAD, "changed_paths": []},
            authority=authority(),
            change="example",
            changed=False,
            intent_tree_ref=HEAD,
        )
    assert failure.value.outcome.verdict == "unknown"


@pytest.mark.parametrize("timeout", [0.01, 0.0])
def test_git_deadline_retains_process_evidence_and_never_starts_expired_work(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, timeout: float
) -> None:
    """The existing Git failure surface owns deadline and native timeout evidence."""
    repo = init_git_repo(tmp_path / "repo")
    spawned: list[tuple[str, ...]] = []

    def expire(_root: Path, command: tuple[str, ...], **kwargs):
        spawned.append(command)
        assert kwargs["timeout"] == timeout
        raise subprocess.TimeoutExpired(command, timeout, b"partial", b"waiting")

    monkeypatch.setattr(process_adapter, "run_command", expire)
    with pytest.raises(git_adapter.GitExecutionError, match="git_process_timed_out") as failure:
        git_adapter.run_git(repo, "status", timeout=timeout)
    assert failure.value.command[-1] == "status"
    assert failure.value.cwd == repo.resolve().as_posix()
    assert failure.value.observation["timeout_seconds"] == timeout
    assert failure.value.observation["stdout"] == ("partial" if timeout else "")
    assert failure.value.observation["stderr"] == ("waiting" if timeout else "")
    assert bool(spawned) == bool(timeout)


@pytest.mark.parametrize("startup_delay", [0, 0.75])
def test_native_git_transport_timeout_kills_and_reaps_the_owned_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, startup_delay: float
) -> None:
    """An established child is killed and reaped regardless of its startup speed."""
    repo = init_git_repo(tmp_path / "repo")
    monkeypatch.setattr(git_adapter, "git_executable", lambda _env: sys.executable)
    communicate = subprocess.Popen.communicate
    connection: socket.socket | None = None
    late = tmp_path / "late"
    observed: list[subprocess.Popen] = []
    with socket.socket() as listener:
        listener.bind(("localhost", 0))
        listener.listen(1)
        listener.settimeout(0.5)
        program = (
            "import pathlib, socket, time\n"
            f"deadline = time.monotonic() + {seconds('tool') - 5!r}\n"
            f"time.sleep({startup_delay}); print('started', flush=True)\n"
            "while True:\n"
            "    try:\n"
            f"        s = socket.create_connection({listener.getsockname()!r},"
            " timeout=max(0.0, deadline - time.monotonic()))\n"
            "        break\n"
            "    except OSError:\n"
            "        if time.monotonic() >= deadline:\n"
            "            raise\n"
            "        time.sleep(0.2)\n"
            "s.settimeout(None); s.sendall(b'R'); s.recv(1)\n"
            f"pathlib.Path({str(late)!r}).write_text('escaped')"
        )

        def communicate_after_readiness(process, input_data=None, timeout=None):
            nonlocal connection
            if timeout is not None and connection is None:
                until = time.monotonic() + seconds("tool")
                while True:
                    try:
                        connection, _ = listener.accept()
                        break
                    except TimeoutError:
                        if time.monotonic() >= until:
                            raise
                connection.settimeout(10)
                assert connection.recv(1) == b"R"
                observed.append(process)
            return communicate(process, input_data, timeout=timeout)

        monkeypatch.setattr(subprocess.Popen, "communicate", communicate_after_readiness)
        try:
            with pytest.raises(
                git_adapter.GitExecutionError, match="git_process_timed_out"
            ) as failure:
                git_adapter.run_git(repo, "-c", program, timeout=0.5)
            assert connection is not None
            assert connection.recv(1) == b""
            assert observed
            assert observed[0].returncode is not None
        finally:
            if connection is not None:
                connection.close()
    assert failure.value.command[0] == sys.executable
    assert failure.value.observation["stdout"] == "started\n"
    assert failure.value.observation["timeout_seconds"] == pytest.approx(0.5)
    assert not late.exists()


def _signalled_command(returncode: int, stdout: str, stderr: str):
    """Simulate a Git process that a signal ended, with the check behaviour of run_command."""

    def run(_root: Path, command: tuple[str, ...], **kwargs: object):
        completed = subprocess.CompletedProcess(command, returncode, stdout, stderr)
        if kwargs.get("check"):
            completed.check_returncode()
        return completed

    return run


@pytest.mark.parametrize("check", [False, True])
def test_a_git_ended_by_a_signal_is_no_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, check: bool
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    monkeypatch.setattr(
        process_adapter, "run_command", _signalled_command(-6, "", "Assertion failed")
    )

    with pytest.raises(git_adapter.GitExecutionError, match="git_process_signaled") as failure:
        git_adapter.run_git(repo, "status", check=check)

    assert failure.value.code == git_adapter.GIT_PROCESS_SIGNALED
    assert failure.value.reason == "terminated_by_signal"
    assert failure.value.cause == "signal 6"
    assert failure.value.outcome.verdict == "unknown"
    assert failure.value.command[-1] == "status"
    assert failure.value.observation == {
        "signal": 6,
        "returncode": -6,
        "stdout": "",
        "stderr": "Assertion failed",
    }


@pytest.mark.parametrize(
    ("returncode", "check"),
    [(1, False), (128, False), (1, True), (128, True)],
    ids=["1-unchecked", "128-unchecked", "1-checked", "128-checked"],
)
def test_a_git_that_exited_nonzero_still_answers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, returncode: int, *, check: bool
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    monkeypatch.setattr(
        process_adapter, "run_command", _signalled_command(returncode, "", "rejected")
    )

    if check:
        with pytest.raises(subprocess.CalledProcessError) as caught:
            git_adapter.run_git(repo, "status", check=True)
        assert caught.value.returncode == returncode
    else:
        completed = git_adapter.run_git(repo, "status", check=False)
        assert completed.returncode == returncode


@pytest.mark.parametrize(
    ("returncode", "check"), [(-9, False), (-9, True), (128, False), (1, True)]
)
def test_network_git_answers_only_from_a_git_that_exited(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, returncode: int, *, check: bool
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    monkeypatch.setattr(
        process_adapter, "run_command", _signalled_command(returncode, "", "rejected")
    )

    if returncode < 0:
        with pytest.raises(git_adapter.GitExecutionError, match="git_process_signaled") as failure:
            git_adapter.run_network_git(repo, "ls-remote", "origin", check=check)
        assert failure.value.outcome.verdict == "unknown"
    elif check:
        with pytest.raises(subprocess.CalledProcessError) as caught:
            git_adapter.run_network_git(repo, "ls-remote", "origin", check=True)
        assert caught.value.returncode == returncode
    else:
        assert git_adapter.run_network_git(repo, "ls-remote", "origin").returncode == returncode
