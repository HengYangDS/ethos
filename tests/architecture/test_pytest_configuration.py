"""ETHOS's native pytest and coverage configuration keeps the suite's obligations."""

import ast
import json
import os
import sys
import tomllib
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from coverage.results import should_fail_under
from hypothesis import settings
from hypothesis.configuration import storage_directory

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


def _run_native_pytest(
    tmp_path: Path, case: Path, *, workers: int = 0
) -> subprocess.CompletedProcess[str]:
    """Run isolated cases under ETHOS's own pytest carrier."""
    return run_command(
        tmp_path,
        (
            sys.executable,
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
        timeout=60,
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


# The cases that prove the host's real process table. `tests/conftest.py` binds that table empty
# for every other case; one that needed the real table without the marker still passes on the empty
# listing, and no static check can tell that from the code. Pinning the set here makes adding or
# removing one a deliberate edit beside that fixture, whose docstring states the obligation.
_EXIT = "tests/unit/adapters/repo/hook/test_exit.py"
_RETIREMENT = "tests/unit/adapters/repo/runtime/test_retirement.py"
_LISTING = "tests/unit/adapters/repo/runtime/test_retirement_listing.py"
_PROCESS_TABLE_CASES = frozenset(
    {
        (_EXIT, "test_a_running_process_that_uses_the_runtime_blocks_the_exit"),
        (_RETIREMENT, "test_live_native_process_keeps_generation_until_exit"),
        (_RETIREMENT, "test_process_observer_resolves_native_authority"),
        (_RETIREMENT, "test_unknown_operational_observation_defers_cleanup"),
        (_LISTING, "test_a_failing_process_lister_leaves_consumers_unknown"),
        (_LISTING, "test_a_host_without_a_process_lister_removes_no_generation"),
        (_LISTING, "test_a_listing_can_leave_out_one_process"),
    }
)


def _is_process_table_marker(node: ast.expr) -> bool:
    """Whether one expression is the marker: bare, called, or under an alias bound to that name."""
    inner = node.func if isinstance(node, ast.Call) else node
    if isinstance(inner, ast.Attribute):
        return inner.attr == "host_process_table"
    return isinstance(inner, ast.Name) and inner.id == "host_process_table"


def _site_marks(node: ast.expr) -> bool:
    """Whether one decorator carries the marker: as itself, or in a `marks=` argument beneath it."""
    for child in ast.walk(node):
        if _is_process_table_marker(child):
            return True
        if isinstance(child, ast.Call):
            for keyword in child.keywords:
                values = _elements(keyword.value)
                if keyword.arg == "marks" and any(map(_is_process_table_marker, values)):
                    return True
    return False


def _elements(node: ast.expr) -> list[ast.expr]:
    """The members of a list or tuple literal, else the expression itself."""
    return list(node.elts) if isinstance(node, (ast.List, ast.Tuple)) else [node]


def _scan_marker(tree: ast.Module) -> tuple[set[str], list[int]]:
    """The cases `host_process_table` reaches in one module, and any use of it left unattributed.

    Everything pytest honours is a site here: a decorator on a function or a class, a `marks=` given
    to `parametrize` or `param`, and a module-level `pytestmark`. Every reference to the name must
    sit inside one of them, so a form pytest honours and this scan does not cannot pass silently:
    the scan reports it by line and the test refuses.
    """
    marked: set[str] = set()
    known: set[int] = set()

    def take(node: ast.expr) -> bool:
        """Record one decorator as attributed, and say whether it carries the marker."""
        if not _site_marks(node):
            return False
        known.update(
            id(child) for child in ast.walk(node) if isinstance(child, (ast.Attribute, ast.Name))
        )
        return True

    module_wide = False
    for node in tree.body:
        if not isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        if not any(isinstance(item, ast.Name) and item.id == "pytestmark" for item in targets):
            continue
        if node.value is None:
            continue
        module_wide = any(map(_is_process_table_marker, _elements(node.value)))
        if module_wide:
            known.update(
                id(child)
                for child in ast.walk(node.value)
                if isinstance(child, (ast.Attribute, ast.Name))
            )

    def reaches(node: ast.AST) -> bool:
        """Whether a definition's decorators carry the marker, attributing every one of them."""
        found = False
        for decorator in getattr(node, "decorator_list", ()):
            found = take(decorator) or found
        return found

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            if reaches(node):
                marked.update(
                    item.name
                    for item in node.body
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and item.name.startswith("test")
                )
            continue
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if (module_wide or reaches(node)) and node.name.startswith("test"):
            marked.add(node.name)

    def is_marker_name(child: ast.AST) -> bool:
        if isinstance(child, ast.Attribute):
            return child.attr == "host_process_table"
        return isinstance(child, ast.Name) and child.id == "host_process_table"

    stray = sorted(
        {
            child.lineno
            for child in ast.walk(tree)
            if is_marker_name(child) and id(child) not in known
        }
    )
    return marked, stray


def _marked_process_table_cases() -> tuple[set[tuple[str, str]], list[str]]:
    """Every case the marker reaches, as (path, name), and each use left unattributed."""
    marked: set[tuple[str, str]] = set()
    stray: list[str] = []
    for path in (ROOT / "tests").rglob("*.py"):
        relative = path.relative_to(ROOT).as_posix()
        names, lines = _scan_marker(ast.parse(path.read_text(encoding="utf-8")))
        marked.update((relative, name) for name in names)
        stray.extend(f"{relative}:{line}" for line in lines)
    return marked, stray


def test_the_host_process_table_marker_marks_exactly_the_declared_cases() -> None:
    """One declaration names the cases that read the host's table, and the suite matches it."""
    declared = tomllib.loads(PYTEST_CONFIG.read_text(encoding="utf-8"))["pytest"]["markers"]
    assert any(item.startswith("host_process_table:") for item in declared)
    marked, stray = _marked_process_table_cases()
    assert stray == [], stray
    assert marked == _PROCESS_TABLE_CASES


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
