"""ETHOS's native pytest and coverage configuration keeps the suite's obligations."""

import json
import os
import re
import sys
import tomllib
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from coverage.results import should_fail_under
from hypothesis import settings
from hypothesis.configuration import storage_directory

import ethos
from ethos.adapters.process import run_command
from tests.support.git_isolation import GIT_ISOLATION
from tests.support.governed_repository import init_git_repo

if TYPE_CHECKING:
    import subprocess

ROOT = Path(__file__).resolve().parents[2]
PYTEST_CONFIG = ROOT / ".config/checks/pytest/pytest.toml"
_QUEUE = """\
import os, time
from pathlib import Path
import pytest

@pytest.mark.parametrize("index", range(80))
def test_worker_loss(index):
    with (Path(__file__).parent / f"case-{{index}}").open("a") as stream:
        stream.write("after\\n" if Path(__file__).with_name("failed").exists() else "before\\n")
    if index == 0 and {failure!r} == 'crash':
        os._exit(86)
    assert index != 0 or {failure!r} != 'assertion'
    time.sleep(0.05)
"""

# A case that reaches the guarded call without the marker must fail on an interpreter that strips
# assertions, which is what `pytest.fail` buys over `assert` and over `refuse()`. pytest refuses to
# run a whole session under `-O`, so this is asked of the stub itself, in its own interpreter.
_STRAY_LISTING = """\
import importlib.util
import sys
from pathlib import Path

root = Path(sys.argv[1])
sys.path.insert(0, str(root))
spec = importlib.util.spec_from_file_location("ethos_conftest", root / "tests/conftest.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
stub = getattr(module, "_no_command_output")
try:
    stub(root, ("ps", "-axww"))
except BaseException as failure:
    print(type(failure).__module__ + "." + type(failure).__name__)
else:
    print("returned")
"""

# The same call, marked and unmarked, in one session: the marker must be the only difference
# between the empty listing and the host's. Written as one case against the host, this would pass
# on any interpreter that never loaded the fixture at all, which is every interpreter whose
# `--rootdir` is not this repository.
_MARKED_LISTING = """\
from pathlib import Path

import pytest

from ethos.adapters.repo.runtime import retirement


def observe() -> str:
    return retirement.process_commands(Path("."))


def test_an_unmarked_case_reads_the_stub():
    assert observe() == ""


@pytest.mark.host_process_table
def test_a_marked_case_reads_the_host():
    assert observe() != ""
"""


# Started the way an asynchronous job of a shell without job control is: SIGINT ignored, an ignore
# that survives the exec into pytest and from there into every worker.
_IGNORING_START = (
    "import os, signal, sys\n"
    "signal.signal(signal.SIGINT, signal.SIG_IGN)\n"
    "os.execv(sys.executable, [sys.executable, *sys.argv[1:]])\n"
)
_DISPOSITION = """\
import signal


def test_the_case_sees_the_interpreters_own_handler():
    assert signal.getsignal(signal.SIGINT) is signal.default_int_handler
"""


def _run_native_pytest(
    tmp_path: Path,
    case: Path,
    *,
    workers: int = 0,
    suite: bool = False,
    launch: tuple[str, ...] = (),
) -> subprocess.CompletedProcess[str]:
    """Run isolated cases under ETHOS's own pytest carrier.

    `suite` writes the case directory's `conftest.py` to load this repository's own as a plugin, as
    the suite's cases see it; `launch` is the interpreter arguments placed before `-m pytest`.
    """
    if suite:
        (tmp_path / "conftest.py").write_text(
            'pytest_plugins = ["tests.conftest"]\n', encoding="utf-8"
        )
    return run_command(
        tmp_path,
        (
            sys.executable,
            *launch,
            "-m",
            "pytest",
            "-c",
            str(PYTEST_CONFIG),
            f"--rootdir={tmp_path}",
            f"--basetemp={tmp_path / 'owned-temp'}",
            "-o",
            f"cache_dir={tmp_path / 'cache'}",
            f"--numprocesses={workers}",
            "-q",
            str(case),
        ),
        timeout=120,
        env={"PYTHONPATH": str(ROOT)} if suite else None,
        remove_env=(
            "PYTEST_ADDOPTS",
            "PYTEST_XDIST_WORKER",
            "PYTEST_XDIST_AUTO_NUM_WORKERS",
            "PYTHONPATH",
        ),
    )


def test_the_coverage_floor_rejects_below_95_percent_at_its_precision() -> None:
    """Coverage's own comparison rejects 94.99 and accepts 95.00 under the declared floor."""
    carrier = (ROOT / ".config/checks/coverage/coverage.toml").read_text(encoding="utf-8")
    report = tomllib.loads(carrier)["tool"]["coverage"]["report"]

    assert report["fail_under"] >= 95
    assert should_fail_under(94.99, report["fail_under"], report["precision"])
    assert not should_fail_under(95.00, report["fail_under"], report["precision"])


def test_each_case_inherits_the_suite_environment(pytestconfig: pytest.Config) -> None:
    """The suite, not a runner, sets what each case and its children inherit."""
    overlay = {
        os.environ[f"GIT_CONFIG_KEY_{index}"]: os.environ[f"GIT_CONFIG_VALUE_{index}"]
        for index in range(int(os.environ["GIT_CONFIG_COUNT"]))
    }
    assert overlay.keys() == {"init.templateDir", *dict(GIT_ISOLATION)}
    assert set(GIT_ISOLATION) <= set(overlay.items())
    # Bytecode is shared under a named prefix, the probe's scratch, never beside the sources.
    if os.environ.get("PYTHONPYCACHEPREFIX"):
        assert "PYTHONDONTWRITEBYTECODE" not in os.environ
        assert not sys.dont_write_bytecode
    else:
        assert os.environ["PYTHONDONTWRITEBYTECODE"] == "1"
        assert sys.dont_write_bytecode
    assert Path(os.environ["ETHOS_NODE_PACKAGE_SUPPLY"]).is_absolute()
    assert Path(os.environ.get("UV_CACHE_DIR", ROOT)).is_absolute()
    assert "ETHOS_NATIVE_OUTPUT_DIR" not in os.environ
    results = pytestconfig.option.allure_report_dir
    assert results is None or Path(results).parts[-2:] == ("allure", "results")


def test_a_test_repository_commits_without_background_maintenance(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A fixture commit starts no detached maintenance, so objects stay as the test wrote them."""
    traces = tmp_path / "trace2"
    traces.mkdir()
    monkeypatch.setenv("GIT_TRACE2_EVENT", traces.as_posix())

    init_git_repo(tmp_path / "repo")

    started = [
        event["argv"]
        for trace in traces.iterdir()
        for line in trace.read_text(encoding="utf-8").splitlines()
        if (event := json.loads(line))["event"] == "start"
    ]
    assert started
    assert [argv for argv in started if "maintenance" in argv] == []


# The cases pytest marks with `host_process_table`, one entry per collected case. The check reads
# pytest's own collection, so every form the mark reaches counts — a decorator, a class mark, a
# `marks=` on one param, a hook, or a name built at run time — and a case that carries the mark
# cannot be added without an edit here. The check enforces no more than that: a case that reads the
# host's table without the mark is not compared against anything, and `tests/conftest.py`, which
# binds the table empty for every unmarked case, is what would answer it.
_EXIT = "tests/unit/adapters/repo/hook/test_exit.py"
_RETIREMENT = "tests/unit/adapters/repo/runtime/test_retirement.py"
_LISTING = "tests/unit/adapters/repo/runtime/test_retirement_listing.py"


def _case(path: str, name: str) -> str:
    """One collected case's node id, as pytest prints it."""
    return f"{path}::{name}"


_PROCESS_TABLE_CASES = frozenset(
    {
        _case(_EXIT, "test_a_running_process_that_uses_the_runtime_blocks_the_exit"),
        _case(_RETIREMENT, "test_unknown_operational_observation_defers_cleanup[exit]"),
        _case(_RETIREMENT, "test_unknown_operational_observation_defers_cleanup[stderr]"),
        _case(_RETIREMENT, "test_unknown_operational_observation_defers_cleanup[timeout]"),
        _case(_RETIREMENT, "test_unknown_operational_observation_defers_cleanup[common]"),
        _case(_RETIREMENT, "test_unknown_operational_observation_defers_cleanup[config]"),
        _case(_RETIREMENT, "test_unknown_operational_observation_defers_cleanup[worktrees]"),
        _case(_RETIREMENT, "test_unknown_operational_observation_defers_cleanup[binding]"),
        _case(_RETIREMENT, "test_live_native_process_keeps_generation_until_exit[32]"),
        _case(_RETIREMENT, "test_live_native_process_keeps_generation_until_exit[80]"),
        _case(_RETIREMENT, "test_process_observer_resolves_native_authority"),
        _case(_LISTING, "test_a_listing_can_leave_out_one_process"),
        _case(_LISTING, "test_a_failing_process_lister_leaves_consumers_unknown[fails]"),
        _case(_LISTING, "test_a_failing_process_lister_leaves_consumers_unknown[writes-errors]"),
        _case(_LISTING, "test_a_host_without_a_process_lister_removes_no_generation"),
    }
)


# One collected node id, exactly as pytest prints it under `-q`: no indentation, no trailing text.
# The tail takes anything but a newline because a parametrised id keeps the parameter's own text,
# spaces included (`test_x[hello world]`).
_NODE_ID = re.compile(r"tests/[^\s:]+\.py::[^\n]+")

# The one summary line `--collect-only -q` ends with: `15/10364 tests collected (10349
# deselected) in 7.99s`, whose parenthesised part appears only when cases were deselected.
_COLLECTION_SUMMARY = re.compile(r"\d+/\d+ tests? collected(?: \(\d+ deselected\))? in [\d.]+s")


def _collect_marked_cases(tmp_path: Path) -> list[str]:
    """The cases pytest itself marks with `host_process_table`, from its collection of the suite."""
    result = run_command(
        ROOT,
        (
            sys.executable,
            "-m",
            "pytest",
            "-c",
            str(PYTEST_CONFIG),
            f"--rootdir={ROOT}",
            "-o",
            f"cache_dir={tmp_path / 'cache'}",
            "-n",
            "0",
            "--collect-only",
            "-q",
            "-m",
            "host_process_table",
        ),
        timeout=300,
        remove_env=(
            "PYTEST_ADDOPTS",
            "PYTEST_XDIST_WORKER",
            "PYTEST_XDIST_AUTO_NUM_WORKERS",
            "PYTHONPATH",
        ),
    )
    assert result.returncode == 0, result.stdout + result.stderr
    # Every non-empty line is either a node id or the collection summary; anything else — an
    # import-time print, a plugin banner, an indented line — is refused rather than read as a
    # collected case or dropped. The lines stay unstripped, so surrounding whitespace makes a line
    # match no shape instead of matching one.
    collected: list[str] = []
    unshaped: list[str] = []
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        if _NODE_ID.fullmatch(line):
            collected.append(line)
        elif _COLLECTION_SUMMARY.fullmatch(line):
            continue
        else:
            unshaped.append(line)
    assert unshaped == [], unshaped
    return collected


def test_the_host_process_table_marker_marks_exactly_the_declared_cases(tmp_path: Path) -> None:
    """One declaration names the cases that read the host's table, and pytest agrees."""
    table = tomllib.loads(PYTEST_CONFIG.read_text(encoding="utf-8")).get("pytest")
    assert isinstance(table, dict), "the pytest config carries a [pytest] table"
    declared = table.get("markers")
    assert isinstance(declared, list), "pytest.markers is a list of declared markers"
    assert all(isinstance(item, str) for item in declared), declared
    assert any(item.startswith("host_process_table:") for item in declared)
    collected = _collect_marked_cases(tmp_path)
    # Lists, not sets: a node id collected twice is a difference the declaration cannot explain.
    undeclared = sorted(set(collected) - _PROCESS_TABLE_CASES)
    uncollected = sorted(_PROCESS_TABLE_CASES - set(collected))
    repeated = sorted({case for case in collected if collected.count(case) > 1})
    assert (undeclared, uncollected, repeated) == ([], [], []), (
        f"marked but undeclared: {undeclared}; declared but unmarked: {uncollected}; "
        f"collected more than once: {repeated}"
    )


def test_the_stray_command_guard_fails_rather_than_asserts(tmp_path: Path) -> None:
    """The stub's refusal survives the interpreter that strips assertions.

    The harness answers one command and fails the case that runs any other, so a case that reaches
    the process runner without the marker must go red. Written as an assertion `-O` would drop it;
    written as `refuse()`, whose `OutcomeError` is a `ValueError`, the very callers this guard
    exists for would absorb it and the case would pass on a command it never meant to run.
    """
    probe = tmp_path / "probe.py"
    probe.write_text(_STRAY_LISTING, encoding="utf-8")
    result = run_command(
        tmp_path,
        (sys.executable, "-O", "-I", str(probe), str(ROOT)),
        timeout=60,
        remove_env=("PYTEST_ADDOPTS", "PYTHONPATH"),
    )
    assert result.returncode == 0, result.stdout + result.stderr
    # `pytest.fail`'s own exception, derived from the attributes rather than spelled by name: the
    # probe prints `type(failure).__module__ + "." + type(failure).__name__`, so this mirrors that
    # rendering with `__name__`, not `__qualname__` (the two agree only for a top-level class). A
    # pytest-side rename of the class would silently break a literal while this stays correct.
    exception = pytest.fail.Exception
    expected = f"{exception.__module__}.{exception.__name__}"
    assert result.stdout.strip() == expected, result.stdout


def test_the_marker_is_the_only_difference_from_the_stub(tmp_path: Path) -> None:
    """The marker is the one way to the real observation, and it is a way.

    Without this, a later change that binds the two names unconditionally — or one that never
    binds them — leaves the seven real readers testing the stub they meant to escape. Both cases
    run in one session so the marker is the only difference between them, and the session loads
    this repository's own `conftest.py`, without which neither case would reach the fixture.
    """
    case = tmp_path / "test_marker.py"
    case.write_text(_MARKED_LISTING, encoding="utf-8")
    result = _run_native_pytest(tmp_path, case, suite=True)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize(
    ("suite", "workers"),
    [(True, 0), (True, 1), (False, 0)],
    ids=["controller", "worker", "without-the-suite"],
)
def test_a_run_started_with_sigint_ignored_delivers_it_to_its_cases(
    tmp_path: Path, *, suite: bool, workers: int
) -> None:
    """The suite restores an inherited SIGINT ignore, so those cases do not depend on their start.

    Without it, the cases that deliver `SIGINT` to their own process see it discarded when the run
    is an asynchronous job of a non-interactive shell. Without workers the controller runs the
    case itself; with one, the path the gate takes, the worker inherits what the controller
    restored. The run without the suite's `conftest.py` is the control: the ignore reaches the case
    and fails it, so the other two are not passing by accident.
    """
    case = tmp_path / "test_disposition.py"
    case.write_text(_DISPOSITION, encoding="utf-8")
    result = _run_native_pytest(
        tmp_path, case, workers=workers, suite=suite, launch=("-c", _IGNORING_START)
    )
    assert result.returncode == (0 if suite else 1), result.stdout + result.stderr


def test_hypothesis_runs_the_reproducible_proof_profile(pytestconfig: pytest.Config) -> None:
    """Unless a profile is selected, Hypothesis is derandomized with no deadline or database."""
    proof = settings.get_profile("proof")
    assert (proof.derandomize, proof.deadline, proof.database) == (True, None, None)
    if pytestconfig.getoption("hypothesis_profile") is None:
        current = settings()
        assert (current.derandomize, current.deadline, current.database) == (True, None, None)


def test_hypothesis_storage_defers_to_its_native_variable() -> None:
    """A named `HYPOTHESIS_STORAGE_DIRECTORY` holds Hypothesis's storage, else the tool cache."""
    named = os.environ.get("HYPOTHESIS_STORAGE_DIRECTORY")
    worker = os.environ.get("PYTEST_XDIST_WORKER", "local")
    expected = Path(named) if named else ROOT / "build/runtime/tool-cache/hypothesis" / worker
    assert storage_directory(intent_to_write=False).path == expected


@pytest.mark.parametrize("failure", ["none", "cached", "crash", "assertion"])
def test_a_failed_parallel_run_stops_without_replay(tmp_path: Path, failure: str) -> None:
    """Workers stop at the first failure, never replay a lost case, and run failures first."""
    assert (
        "timeout_method" not in tomllib.loads(PYTEST_CONFIG.read_text(encoding="utf-8"))["pytest"]
    )
    if failure == "cached":
        (tmp_path / "cache/v/cache").mkdir(parents=True)
        (tmp_path / "cache/v/cache/lastfailed").write_text(
            '{"test_queue.py::test_worker_loss[79]": true}', encoding="utf-8"
        )
    (tmp_path / "conftest.py").write_text(
        "from pathlib import Path\ndef pytest_testnodedown(node, error):\n"
        "    if error: Path(__file__).with_name('failed').touch()\n"
        "def pytest_runtest_logreport(report):\n"
        "    if report.failed: Path(__file__).with_name('failed').touch()\n",
        encoding="utf-8",
    )
    test = tmp_path / "test_queue.py"
    test.write_text(_QUEUE.format(failure=failure), encoding="utf-8")

    result = _run_native_pytest(tmp_path, test, workers=2)

    failed = failure not in {"none", "cached"}
    assert (result.returncode != 0) is failed, result.stdout + result.stderr
    observations = [path.read_text().strip() for path in tmp_path.glob("case-*")]
    assert set(observations) <= {"before", "after"}
    assert (tmp_path / "case-0").read_text() == "before\n"
    assert observations.count("after") <= 3 if failed else len(observations) == 80, observations
    if failure == "cached":
        assert (tmp_path / "case-79").stat().st_mtime_ns < (tmp_path / "case-40").stat().st_mtime_ns
    if failure == "crash":
        for fragment in ("worker 'gw", "crashed while running", "::test_worker_loss[0]"):
            assert fragment in result.stdout + result.stderr


def test_native_tmp_path_policy_reclaims_passed_case_before_next_case(tmp_path: Path) -> None:
    """The pytest policy bounds scratch during the run, not only at session exit."""
    marker = tmp_path / "first-path.txt"
    case = tmp_path / "test_retention.py"
    case.write_text(
        "from pathlib import Path\n"
        f"MARKER = Path({marker.as_posix()!r})\n\n"
        "def test_create(tmp_path):\n"
        "    (tmp_path / 'payload').write_bytes(b'owned')\n"
        "    MARKER.write_text(str(tmp_path))\n\n"
        "def test_verify():\n"
        "    assert not Path(MARKER.read_text()).exists()\n",
        encoding="utf-8",
    )
    result = _run_native_pytest(tmp_path, case)
    assert result.returncode == 0, result.stdout + result.stderr
    assert marker.is_file()


def test_native_failure_report_never_renders_frame_arguments(tmp_path: Path) -> None:
    """A failure report stays bounded however large the interrupted state is."""
    marker = tmp_path / "rendered.txt"
    case = tmp_path / "test_report.py"
    case.write_text(
        "from pathlib import Path\n\n"
        "class State:\n"
        "    def __repr__(self):\n"
        f"        Path({marker.as_posix()!r}).touch()\n"
        "        return 'State()'\n\n"
        "def observe(state):\n"
        "    raise RuntimeError('interrupted')\n\n"
        "def test_interrupted():\n"
        "    observe(State())\n",
        encoding="utf-8",
    )
    result = _run_native_pytest(tmp_path, case)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "RuntimeError: interrupted" in result.stdout
    assert not marker.exists()


def test_the_suite_imports_this_checkout_whichever_route_put_it_on_the_path() -> None:
    """Whoever put the source on `sys.path`, the module under test is this tree's copy.

    The ruling of 2026-11-14 leaves the import path to the environment, so this asserts the copy a
    run imports rather than which carrier declared it: an editable install's `.pth` and an
    inherited `PYTHONPATH` are both legitimate routes, and dropping this carrier's `pythonpath`, as
    `configuration-reference-gaps` plans, neither breaks this test nor needs it changed.
    """
    assert Path(ethos.__file__).resolve().is_relative_to(ROOT / "src")


def test_the_carrier_names_no_source_outside_this_checkout() -> None:
    """Every `pythonpath` entry resolves inside this checkout, and a declared list is exact.

    This is what survives of the exact entry list: a foreign tree listed here is the failure the
    removed assertion caught, and while the key is declared the entries are exactly the checkout
    root and the source tree. An added in-tree entry would put a second copy of a module on the
    path, and a dropped root entry leaves `tests` unimportable; once
    `configuration-reference-gaps` drops the key the tuple is empty and the property holds,
    which is why the removal path stays open.
    """
    carrier = tomllib.loads(PYTEST_CONFIG.read_text(encoding="utf-8"))["pytest"]
    entries = carrier.get("pythonpath", [])
    # pytest resolves a relative entry from the config file's own directory.
    inside = [(PYTEST_CONFIG.parent / entry).resolve() for entry in entries]
    outside = [path for path in inside if not path.is_relative_to(ROOT)]
    assert outside == []
    declared = (ROOT.resolve(), (ROOT / "src").resolve())
    assert not entries or tuple(sorted(inside)) == tuple(sorted(declared))
