"""Deterministic subprocess doubles for coverage tests."""

import signal
import socket
import subprocess
import sys
import threading
import time
from contextlib import ExitStack
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Any
from typing import NoReturn

import ethos.adapters.process as process_adapter
from ethos.repository.paradigm.parameters import seconds

if TYPE_CHECKING:
    from collections.abc import Callable


def completed(
    stdout: str = "", stderr: str = "", returncode: int = 0, *, command: str = "git"
) -> subprocess.CompletedProcess[str]:
    """Build a text-mode completed process with a stable synthetic command."""
    return subprocess.CompletedProcess([command], returncode, stdout, stderr)


def refusing_git(*_args, **_options) -> NoReturn:
    """Raise what Git raises when it refuses a read, as both bound readers see it."""
    raise subprocess.CalledProcessError(128, ("git",), b"", b"fatal: refused")


def signalling_git(marker: str) -> Callable[..., Any]:
    """End the Git call whose argv holds `marker` by SIGABRT; every other call runs natively."""
    native = process_adapter.run_command

    def run(root: Path, command: tuple[str, ...], **kwargs: Any):
        if marker in command:
            completed = subprocess.CompletedProcess(
                command, -6, "" if kwargs.get("text", True) else b"", "Assertion failed"
            )
            if kwargs.get("check"):
                completed.check_returncode()
            return completed
        return native(root, command, **kwargs)

    return run


def interrupt_main(signum: int) -> None:
    """Deliver a signal to this process's main thread, where Python runs its handlers.

    A process-directed `kill` to oneself lets the kernel pick any thread that does not block the
    signal, and a pytest-xdist worker runs other threads, so the interrupt could arrive after the
    boundary a test chose. `pthread_kill` to the main thread is synchronous when the caller is the
    main thread and still reaches it when the caller is a worker thread, as an external interrupt
    would.
    """
    signal.pthread_kill(threading.main_thread().ident or 0, signum)


@contextmanager
def ready_descendant(monkeypatch, before_communication):
    """Observe a real child handshake before fault injection; close every probe handle."""
    communicate = subprocess.Popen.communicate
    connection = None
    with ExitStack() as resources:
        listener = resources.enter_context(socket.create_server(("localhost", 0)))
        # The tool deadline stops a deadlocked child; a loaded host may take longer than ten
        # seconds to start the nested worker that connects, and a host whose ephemeral ports are
        # all in TIME_WAIT refuses a loopback connect with EADDRNOTAVAIL for a moment, so the
        # child retries the connect and `accept` polls until the deadline.
        deadline = seconds("tool")
        # The child gives up five seconds before the parent's deadline, so a connect that
        # succeeds at the end of its window is still accepted.
        listener.settimeout(0.5)
        child = (
            "\nimport socket, time\n"
            f"deadline = time.monotonic() + {max(0.0, deadline - 5)!r}\n"
            "while True:\n"
            "    try:\n"
            f"        s = socket.create_connection({listener.getsockname()!r},"
            " timeout=max(0.0, deadline - time.monotonic()))\n"
            "        break\n"
            "    except OSError:\n"
            "        if time.monotonic() >= deadline:\n"
            "            raise\n"
            "        time.sleep(0.2)\n"
            "s.settimeout(None); s.sendall(b'R'); s.recv(1)"
        )

        def after_ready(process, *args, **kwargs):
            nonlocal connection
            if connection is None:
                until = time.monotonic() + deadline
                while True:
                    try:
                        connection = resources.enter_context(listener.accept()[0])
                        break
                    except TimeoutError:
                        if time.monotonic() >= until:
                            raise
                connection.settimeout(deadline)
                assert connection.recv(1) == b"R"
                before_communication(process, kwargs)
            return communicate(process, *args, **kwargs)

        monkeypatch.setattr(subprocess.Popen, "communicate", after_ready)
        yield child, lambda: connection is not None and connection.recv(1) == b""


def kill_after_marker(root: Path, script: str, args: tuple[str, ...], marker: Path) -> str:
    """Kill one owned child only after its real effect reaches an observable boundary.

    The child runs one ETHOS command, so it reaches its marker within the declared tool deadline.
    """
    script = (
        f"import sys; sys.path.insert(0, {str(Path(__file__).resolve().parents[2])!r})\n" + script
    )
    with (
        marker.with_suffix(".log").open("w+") as output,
        subprocess.Popen(
            [sys.executable, "-B", "-I", "-c", script, *args],
            cwd=root,
            stdin=subprocess.PIPE,
            stdout=output,
            stderr=subprocess.STDOUT,
        ) as child,
    ):
        try:
            deadline = time.monotonic() + seconds("tool")
            while not marker.exists() and child.poll() is None and time.monotonic() < deadline:
                time.sleep(0.02)
            output.seek(0)
            assert marker.exists(), output.read()
            assert child.poll() is None
        finally:
            if child.poll() is None:
                child.kill()
            child.communicate(timeout=10)
    assert child.returncode != 0
    return marker.read_text(encoding="utf-8")


def pause_after_effect(
    owner: Any, name: str, marker: Path, *, matches: Callable[..., bool] = lambda *_: True
) -> None:
    """Inject ACK loss only after a successful real effect selected by the scenario."""
    native = getattr(owner, name)

    def paused(*args, **kwargs):
        result = native(*args, **kwargs)
        if matches(*args):
            assert getattr(result, "returncode", 0) == 0
            staging = marker.with_suffix(".pending")
            staging.write_text(result if isinstance(result, str) else "native-effect-completed")
            staging.replace(marker)
            sys.stdin.read(1)
        return result

    setattr(owner, name, paused)
