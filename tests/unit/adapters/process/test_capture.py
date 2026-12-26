"""Finite native output preserves bytes, text translation and failure custody."""

import locale
import os
import signal
import socket
import subprocess
import sys
import time
from contextlib import ExitStack
from contextlib import suppress
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.process as process_adapter
from ethos.repository.paradigm.parameters import seconds
from tests.support.subprocesses import ready_descendant

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.mark.timeout(60)
@pytest.mark.parametrize("spool_stdout", [False, True])
def test_native_output_is_captured_through_regular_files(
    tmp_path: Path, *, spool_stdout: bool
) -> None:
    """Native stdout is regular-file backed with optional finite diagnostic capture."""
    body = (
        "import os,stat,sys; "
        "assert stat.S_ISREG(os.fstat(1).st_mode); "
        "assert sys.argv[1]=='False' or stat.S_ISREG(os.fstat(2).st_mode); "
        "sys.stdout.buffer.write(b'o' * 8388608); sys.stderr.buffer.write(b'e' * 65536)"
    )
    result = process_adapter.run_command(
        tmp_path,
        (sys.executable, "-c", body, str(spool_stdout)),
        text=False,
        check=True,
        timeout=20,
        spool_stdout=spool_stdout,
    )
    assert (result.stdout, result.stderr) == (b"o" * 8388608, b"e" * 65536)


@pytest.mark.parametrize("text", [False, True])
@pytest.mark.parametrize("outcome", ["success", "nonzero", "timeout"])
def test_bulk_stdout_preserves_native_output_and_closes_capture(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, text: bool, outcome: str
) -> None:
    """A finite producer retains output and closes its invocation-local capture."""
    opened = []
    temporary_file = process_adapter.TemporaryFile

    def capture(*args, **kwargs):
        value = temporary_file(*args, **kwargs)
        opened.append(value)
        return value

    monkeypatch.setattr(process_adapter, "TemporaryFile", capture)
    payload = b"first\r\nsecond\rthird\n" * 65_536
    diagnostic = b"diagnostic\r\nnext\rlast\n"
    body = (
        "import os,stat,sys; "
        "assert all(stat.S_ISREG(os.fstat(fd).st_mode) for fd in (1,2)); "
        "sys.stdout.buffer.write(b'first\\r\\nsecond\\rthird\\n'*65536); "
        "sys.stdout.flush(); sys.stderr.buffer.write(b'diagnostic\\r\\nnext\\rlast\\n'); "
        "sys.stderr.flush(); "
    )
    options = {"text": text, "check": True, "spool_stdout": True}
    expected = "first\nsecond\nthird\n" * 65_536 if text else payload
    if outcome == "success":
        command = (sys.executable, "-c", body + "raise SystemExit(0)")
        result = process_adapter.run_command(tmp_path, command, timeout=5, **options)
        assert result.stdout == expected
        assert result.stderr == ("diagnostic\nnext\nlast\n" if text else diagnostic)
        assert result.returncode == 0
    elif outcome == "nonzero":
        command = (sys.executable, "-c", body + "raise SystemExit(7)")
        with pytest.raises(subprocess.CalledProcessError) as caught:
            process_adapter.run_command(tmp_path, command, timeout=5, **options)
        assert caught.value.returncode == 7
        assert caught.value.stdout == expected
        assert caught.value.stderr == ("diagnostic\nnext\nlast\n" if text else diagnostic)
    else:
        # The timeout starts after the child has written, however long the host takes to start it.
        with ready_descendant(monkeypatch, lambda *_: None) as (handshake, _closed):
            command = (sys.executable, "-c", body + handshake)
            with pytest.raises(subprocess.TimeoutExpired) as caught:
                process_adapter.run_command(tmp_path, command, timeout=1, **options)
        assert caught.value.stdout == payload
        assert caught.value.stderr == diagnostic
    assert len(opened) == 2
    assert all(value.closed for value in opened)


@pytest.mark.parametrize("text", [False, True])
def test_bulk_stdout_timeout_retains_closed_stderr(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, text: bool
) -> None:
    """Closing the diagnostic pipe does not discard bytes when native wait times out."""
    body = (
        "import os,sys; sys.stdout.buffer.write(b'output\\r\\n'); sys.stdout.flush(); "
        "sys.stderr.buffer.write(b'diagnostic\\r\\n'); sys.stderr.flush(); os.close(2); "
    )
    with ready_descendant(monkeypatch, lambda *_: None) as (handshake, _closed):
        command = (sys.executable, "-c", body + handshake)
        with pytest.raises(subprocess.TimeoutExpired) as caught:
            process_adapter.run_command(tmp_path, command, timeout=1, text=text, spool_stdout=True)
    assert caught.value.stdout == b"output\r\n"
    assert caught.value.stderr == b"diagnostic\r\n"


def test_a_timeout_returns_while_a_descendant_holds_the_output(tmp_path: Path) -> None:
    """A timed-out command returns within its bound while its descendant keeps the output open."""
    script = (
        "import subprocess, sys, time\n"
        "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
        "print('started', flush=True)\n"
        "time.sleep(60)\n"
    )
    began = time.monotonic()
    with pytest.raises(subprocess.TimeoutExpired) as expired:
        process_adapter.run_command(tmp_path, (sys.executable, "-c", script), timeout=3)
    assert time.monotonic() - began < 20
    assert b"started" in expired.value.stdout


@pytest.mark.parametrize("parent_returncode", [0, 7])
def test_bulk_stdout_closes_stdout_only_descendant(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, parent_returncode: int
) -> None:
    """A completed finite producer cannot leave its stdout-only descendant alive."""
    launched = []

    def after_ready(process, _options):
        launched.append(process)

    with ready_descendant(monkeypatch, after_ready) as (child, closed):
        body = (
            "import subprocess,sys; print('output',flush=True); "
            f"subprocess.Popen([sys.executable,'-c',{child!r}],stderr=subprocess.DEVNULL)"
            f"; raise SystemExit({parent_returncode})"
        )
        released = False
        try:
            result = process_adapter.run_command(
                tmp_path, (sys.executable, "-c", body), timeout=1, text=False, spool_stdout=True
            )
            assert result.returncode == parent_returncode
            assert result.stdout == b"output\n"
            assert closed()
            released = True
        finally:
            if not released:
                for process in launched:
                    with suppress(ProcessLookupError):
                        os.killpg(process.pid, signal.SIGKILL)


@pytest.mark.parametrize("outcome", ["success", "nonzero", "timeout"])
@pytest.mark.parametrize("spool_stdout", [False, True])
def test_native_command_owns_its_handle_without_an_outer_scope(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, outcome: str, *, spool_stdout: bool
) -> None:
    """Every native command registers and releases one real owned process."""
    started: list[tuple[process_adapter.CommandScope, subprocess.Popen[str]]] = []
    terminated: list[subprocess.Popen[str]] = []
    discarded: list[subprocess.Popen[str]] = []
    start = process_adapter.CommandScope.start
    discard = process_adapter.CommandScope.discard

    def observed_start(
        owner: process_adapter.CommandScope, command: tuple[str, ...], **options: object
    ) -> subprocess.Popen[str]:
        child = start(owner, command, **options)
        started.append((owner, child))
        return child

    killpg = os.killpg

    def observed_group_termination(pid: int, signum: int) -> None:
        child = next(child for _, child in started if child.pid == pid)
        assert signum in {signal.SIGINT, signal.SIGKILL}
        if signum == signal.SIGKILL:
            terminated.append(child)
        killpg(pid, signum)

    monkeypatch.setattr(os, "killpg", observed_group_termination)

    def observed_discard(owner: process_adapter.CommandScope, child: subprocess.Popen[str]) -> None:
        assert (owner, child) in started
        assert child.returncode is not None
        discarded.append(child)
        discard(owner, child)

    monkeypatch.setattr(process_adapter.CommandScope, "start", observed_start)
    monkeypatch.setattr(process_adapter.CommandScope, "discard", observed_discard)
    body = "import time; time.sleep(1)" if outcome == "timeout" else "raise SystemExit(7)"
    if outcome == "success":
        body = "print('complete')"
    command = (sys.executable, "-c", body)
    if outcome == "success":
        result = process_adapter.run_command(
            tmp_path, command, check=True, spool_stdout=spool_stdout
        )
        assert result.returncode == 0
        assert result.stdout == "complete\n"
    else:
        failure = (
            subprocess.TimeoutExpired if outcome == "timeout" else subprocess.CalledProcessError
        )
        with pytest.raises(failure):
            process_adapter.run_command(
                tmp_path,
                command,
                check=True,
                timeout=0.1 if outcome == "timeout" else 2,
                spool_stdout=spool_stdout,
            )
    assert len(started) == 1
    child = started[0][1]
    assert child.returncode is not None
    assert discarded == [child]
    assert terminated == ([child] if outcome != "success" or spool_stdout else [])


def test_cancellation_reaches_native_nox_pytest_worker(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Official executors can release a worker's separately registered native child."""
    source_root = str(Path(process_adapter.__file__).resolve().parents[2])
    marker = tmp_path / "owned-child.pid"
    with ready_descendant(monkeypatch, lambda *_: None) as (body, closed):
        child = (
            "import os; from pathlib import Path; "
            f"Path({str(marker)!r}).write_text(str(os.getpid())); " + body
        )
        (tmp_path / "test_owned.py").write_text(
            "import sys\nfrom pathlib import Path\n"
            f"sys.path.insert(0, {source_root!r})\n"
            "from ethos.adapters.process import command_scope, run_command\n"
            "def test_owned():\n"
            "    with command_scope(handle_termination=True):\n"
            f"        run_command(Path.cwd(), (sys.executable, '-B', '-I', '-c', {child!r}), "
            "timeout=20)\n"
        )
        (tmp_path / "noxfile.py").write_text(
            "import nox, sys\n"
            "nox.options.default_venv_backend = 'none'\n"
            "@nox.session(python=False)\n"
            "def tests(session):\n"
            "    session.run(sys.executable, '-B', '-m', 'pytest', '-n', '1', "
            "'--max-worker-restart=0', '-q', 'test_owned.py')\n"
        )
        command = (sys.executable, "-B", "-m", "nox", "-s", "tests")
        launch = (
            "import sys; from pathlib import Path; from types import SimpleNamespace; "
            f"sys.path.insert(0, {source_root!r}); "
            "from ethos.adapters.process import run_command; from ethos import cli; "
            "application = SimpleNamespace(run_application=lambda _: "
            f"run_command(Path.cwd(), {command!r}, timeout=20, spool_stdout=True)); "
            "native_import = cli.import_module; "
            "cli.import_module = lambda name: application if "
            "name == 'ethos.surface.cli.application' else native_import(name); "
            "sys.argv = ['ethos', 'probe']; cli.main()"
        )
        try:
            with pytest.raises(subprocess.TimeoutExpired):
                process_adapter.run_command(
                    tmp_path,
                    (sys.executable, "-B", "-I", "-c", launch),
                    timeout=0.2,
                    spool_stdout=True,
                )
            assert closed(), "executor interruption lost the worker's registered child"
        finally:
            if marker.exists():
                with suppress(ProcessLookupError):
                    os.killpg(int(marker.read_text()), signal.SIGKILL)


def test_uncooperative_native_command_is_killed_and_reaped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ignoring cooperative interruption cannot retain the owned group or its socket."""
    children = []
    with ready_descendant(monkeypatch, lambda child, _: children.append(child)) as (body, closed):
        command = "import signal; signal.signal(signal.SIGINT, signal.SIG_IGN); " + body
        with pytest.raises(subprocess.TimeoutExpired) as caught:
            process_adapter.run_command(
                tmp_path, (sys.executable, "-c", command), timeout=0.1, spool_stdout=True
            )
        assert caught.value.timeout == pytest.approx(0.1)
        assert children[0].returncode == -signal.SIGKILL
        assert closed()


def test_a_timeout_reports_its_bound_whatever_the_interpreter_reports(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """CPython 3.12 reports the time that was left when no stream is a pipe."""

    def left(self: subprocess.Popen[bytes], **options: float) -> None:
        raise subprocess.TimeoutExpired(self.args, options["timeout"] / 2)

    monkeypatch.setattr(subprocess.Popen, "communicate", left)
    with pytest.raises(subprocess.TimeoutExpired) as caught:
        process_adapter.run_command(
            tmp_path, (sys.executable, "-c", "pass"), timeout=8, spool_stdout=True
        )
    assert caught.value.timeout == 8


def test_nested_scope_cancels_all_registered_groups_with_one_budget(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One interrupt spends one grace for every owned group, not one grace for each."""
    count = 3
    budget = tmp_path / "cancellation-seconds"
    source_root = str(Path(process_adapter.__file__).resolve().parents[2])
    native_communicate = subprocess.Popen.communicate
    with ExitStack() as resources:
        listener = resources.enter_context(socket.create_server(("localhost", 0)))
        listener.settimeout(0.5)
        connections = []
        child = (
            "import os,socket,signal,sys,time; from pathlib import Path\n"
            "signal.signal(signal.SIGINT, signal.SIG_IGN)\n"
            "Path(sys.argv[1]).write_text(str(os.getpid()))\n"
            f"deadline = time.monotonic() + {seconds('tool') - 5!r}\n"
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
        markers = [tmp_path / f"owned-{i}.pid" for i in range(count)]
        commands = [(sys.executable, "-B", "-I", "-c", child, str(m)) for m in markers]
        launch = (
            "import sys; from pathlib import Path; from types import SimpleNamespace; "
            "from concurrent.futures import ThreadPoolExecutor, wait; "
            "from contextvars import copy_context; from time import monotonic; "
            f"sys.path.insert(0, {source_root!r}); "
            "from ethos.adapters.process import command_scope, run_command; from ethos import cli\n"
            "marks={}\n"
            "def app(_):\n"
            f"    with ThreadPoolExecutor(max_workers={count}) as pool:\n"
            "        try:\n"
            "            with command_scope():\n"
            "                try:\n"
            f"                    futures=[pool.submit(copy_context().run, run_command, "
            f"Path.cwd(), c, timeout=10) for c in {commands!r}]\n"
            # A bounded poll, not a blocking result(): an interrupt that a pool thread received
            # reaches this main thread at its next wake-up instead of when the pool finishes.
            "                    while not all(future.done() for future in futures): "
            "wait(futures, timeout=0.05)\n"
            "                    for future in futures: future.result()\n"
            "                except BaseException:\n"
            "                    marks['interrupted']=monotonic(); raise\n"
            "        except BaseException:\n"
            "            marks['cancelled']=monotonic(); raise\n"
            "        finally:\n"
            f"            Path({str(budget)!r}).write_text("
            "str(marks['cancelled']-marks['interrupted']))\n"
            "application=SimpleNamespace(run_application=app)\n"
            "native_import=cli.import_module\n"
            "cli.import_module=lambda name: application if "
            "name=='ethos.surface.cli.application' else native_import(name)\n"
            "sys.argv=['ethos','probe']; cli.main()"
        )

        def ready(process, *args, **kwargs):
            until = time.monotonic() + seconds("tool")
            for _ in range(count):
                while True:
                    try:
                        connection = resources.enter_context(listener.accept()[0])
                        break
                    except TimeoutError:
                        if time.monotonic() >= until:
                            raise
                connection.settimeout(seconds("tool"))
                assert connection.recv(1) == b"R"
                connections.append(connection)
            # The groups ignore SIGINT, so only this scope's own cancellation can end them; the
            # caller observes it without a deadline that could kill the scope mid-cleanup.
            os.kill(process.pid, signal.SIGINT)
            return native_communicate(process, *args, **kwargs)

        monkeypatch.setattr(subprocess.Popen, "communicate", ready)
        try:
            process_adapter.run_command(
                tmp_path, (sys.executable, "-B", "-I", "-c", launch), timeout=seconds("tool")
            )
            assert all(connection.recv(1) == b"" for connection in connections)
            assert float(budget.read_text()) < 1.0
        finally:
            for marker in markers:
                if marker.exists():
                    with suppress(ProcessLookupError):
                        os.killpg(int(marker.read_text()), signal.SIGKILL)


@pytest.fixture
def gbk_locale() -> Iterator[None]:
    """Select a host locale whose encoding is GBK."""
    previous = locale.setlocale(locale.LC_CTYPE)
    for name in ("zh_CN.GBK", "zh_CN.gbk", "zh_CN.GB18030", "zh_CN.gb18030"):
        with suppress(locale.Error):
            locale.setlocale(locale.LC_CTYPE, name)
            break
    else:
        pytest.skip("this host has no GBK locale")
    try:
        yield
    finally:
        locale.setlocale(locale.LC_CTYPE, previous)


@pytest.mark.usefixtures("gbk_locale")
def test_process_text_is_utf8_whatever_the_host_locale(tmp_path: Path) -> None:
    """A command's UTF-8 input and output keep their text under a GBK host locale."""
    body = "import sys; sys.stdout.buffer.write(sys.stdin.buffer.read() + 'b \u2014 c'.encode())"
    result = process_adapter.run_command(
        tmp_path, (sys.executable, "-c", body), stdin="a \u2014 ", check=True, timeout=20
    )
    assert result.stdout == "a \u2014 b \u2014 c"
