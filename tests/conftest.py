"""Shared pytest fixtures for the ETHOS test suite.

The autouse process fixture gives the suite a HERMETIC identity: many tests shell out
to `git commit` in throwaway repos, which fails when the runner has no global
user.name/user.email (the case in CI's clean container — the dominant cause of
"passes locally, red in CI"). Binding GIT_AUTHOR_*/GIT_COMMITTER_* per test makes
the suite self-contained instead of depending on the developer's ambient machine
config. System and user Git config are hidden entirely, while
`init.templateDir` points to a repository-owned empty template directory so
temporary test repositories never inherit developer-global hooks such as
pre-commit. Repository-local config remains authoritative so hook tests exercise
the same `core.hooksPath` semantics as production. The fixture also disables
fsmonitor so temporary test repositories never depend on a host-local filesystem
monitor, and background maintenance so a commit never repacks a test repository's
objects. Native OpenSpec telemetry and update checks are disabled for raw process
probes as well as the public adapter, so background requests cannot delay exit.
"""

import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

import allure
import pytest
from hypothesis import settings
from hypothesis.configuration import set_hypothesis_home_dir

import ethos.adapters.gates.host_admission as host_admission
import ethos.adapters.holder_identity as holder_identity
import ethos.adapters.mutation.publication.observation as publication_observation
import ethos.adapters.repo.runtime.retirement as retirement_runtime
import tests.support.gate_marks as gate_marks
import tests.support.hermetic_lineage as hermetic_lineage
import tests.support.runtime_scenarios as runtime_scenarios
import tests.support.tier_guard as tier_guard
from ethos.adapters.repo.runtime.materialization.node_package_supply import (
    resolve_node_package_supply,
)
from tests.support.git_isolation import GIT_ISOLATION
from tests.support.git_isolation import work_tree_refusal

_REPO_ROOT = Path(__file__).resolve().parents[1]


_NO_LISTING = ("",)


def _no_listing_command(*_args: object, **_kwargs: object) -> tuple[str, ...]:
    """Name no host executable: the listing is answered here, never resolved on this host."""
    return _NO_LISTING


def _no_command_output(
    _root: object, command: object, **_options: object
) -> subprocess.CompletedProcess[str]:
    """Answer the listing alone with no output; any other command fails the case that ran it.

    `run_command` is the retirement module's general runner, so this stub is the one place a later
    caller in that module would silently stop running; the sentinel keeps the two stubs one
    mechanism and leaves such a caller visible.

    `pytest.fail` rather than an assertion, which `-O` strips: the stray caller then gets a
    synthetic success instead of failing its case. Not `refuse()` either, whose `OutcomeError` is a
    `ValueError` and is absorbed by the very callers this guard exists for — `retire_generations`
    records a deferred cleanup, `exit_plan` an unknown observation — so the case would still pass.
    """
    if command != _NO_LISTING:
        pytest.fail(f"an unbound command ran in retirement: {command!r}")
    return subprocess.CompletedProcess((), 0, "", "")


_REAL_NATIVE_LINEAGE = holder_identity.native_lineage


# The host's agent runtime is not the test's: a case starts below no runtime, on the declared
# basis, and a case that needs an observed runtime fixes its own lineage through `observe_session`.
_HARNESS_RUNTIME_PIDS = hermetic_lineage.runtime_ancestor_pids(_REAL_NATIVE_LINEAGE(), os.getpid())


def _hermetic_native_lineage(
    start: int | None = None, *, proc_root: object = None
) -> dict[int, object]:
    """Read the lineage a case sees: the host's own agent runtime ancestors are not runtimes."""
    return hermetic_lineage.hermetic_lineage(
        _REAL_NATIVE_LINEAGE, _HARNESS_RUNTIME_PIDS, start, proc_root=proc_root
    )


# What every case and its children inherit, set once before xdist starts its workers: hidden Git
# configuration with the isolation entries, no prompt, bytecode only under a named prefix,
# absolute tool supplies, no inherited actor and the interpreter's own SIGINT handler.
for _name in [
    key for key in os.environ if key.startswith(("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_"))
]:
    del os.environ[_name]
os.environ.update(
    {
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_COUNT": str(len(GIT_ISOLATION)),
        **{f"GIT_CONFIG_KEY_{index}": key for index, (key, _value) in enumerate(GIT_ISOLATION)},
        **{f"GIT_CONFIG_VALUE_{index}": value for index, (_key, value) in enumerate(GIT_ISOLATION)},
        "GIT_TERMINAL_PROMPT": "0",
    }
)
os.environ.pop("ETHOS_ACTOR", None)
# An asynchronous job of a shell without job control starts with SIGINT ignored. CPython keeps an
# inherited ignore instead of installing `default_int_handler`, the ignore survives exec into every
# worker, and the product honours it, so the cases that deliver SIGINT would see it discarded. The
# interpreter's own handler replaces an ignore and nothing else; a worker then inherits the default
# and installs `default_int_handler` itself.
if signal.getsignal(signal.SIGINT) is signal.SIG_IGN:
    signal.signal(signal.SIGINT, signal.default_int_handler)
if _cache := os.environ.get("UV_CACHE_DIR"):
    os.environ["UV_CACHE_DIR"] = str((_REPO_ROOT / _cache).resolve())
if "ETHOS_NODE_PACKAGE_SUPPLY" not in os.environ:
    os.environ["ETHOS_NODE_PACKAGE_SUPPLY"] = str(resolve_node_package_supply(_REPO_ROOT))
# Under a named prefix, the probe's scratch, every process of the run shares one bytecode cache
# that leaves with it; without one nothing is written beside the sources.
if os.environ.get("PYTHONPYCACHEPREFIX"):
    os.environ.pop("PYTHONDONTWRITEBYTECODE", None)
    sys.dont_write_bytecode = False
else:
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
# A proof is reproducible: `--hypothesis-profile` selects another profile explicitly.
settings.register_profile("proof", derandomize=True, deadline=None, database=None)
settings.load_profile("proof")
if "HYPOTHESIS_STORAGE_DIRECTORY" not in os.environ:
    set_hypothesis_home_dir(
        _REPO_ROOT
        / "build/runtime/tool-cache/hypothesis"
        / os.environ.get("PYTEST_XDIST_WORKER", "local")
    )


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    """Register the report-only tier guard and send Allure results to the attempt's report root.

    The guard's name is the one `-p no:ethos-tier-guard` blocks. allure-pytest reads its directory
    when it configures, so the attempt's root is chosen first and only when none is given.
    """
    config.pluginmanager.register(tier_guard, "ethos-tier-guard")
    config.pluginmanager.register(gate_marks, "ethos-gate-marks")
    if (root := os.environ.get("ETHOS_NATIVE_OUTPUT_DIR")) and not config.option.allure_report_dir:
        config.option.allure_report_dir = str(Path(root) / "allure/results")


@pytest.fixture(autouse=True)
def _report_case_identity(request: pytest.FixtureRequest) -> None:
    """Keep distinct pytest cases separate when display parameters lose information."""
    if request.config.getoption("--alluredir", default=None):
        allure.dynamic.parameter(
            "pytest_nodeid", request.node.nodeid, mode=allure.parameter_mode.HIDDEN
        )


@pytest.fixture(scope="session", autouse=True)
def _governance_executable_supply(tmp_path_factory: pytest.TempPathFactory):
    """Share only a test-owned read-only binary, never mutable runtime state."""
    executable = tmp_path_factory.mktemp("governance-python") / "python"
    shutil.copy(sys.executable, executable)
    executable.chmod(0o555)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(runtime_scenarios, "_GOVERNANCE_PYTHON", executable)
        yield


@pytest.fixture(autouse=True)
def _hermetic_process_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, request: pytest.FixtureRequest
) -> None:
    """Bind deterministic identity and offline native probes without replacing repo policy.

    The host's process table is one of those probes: retirement reads it once per call and refuses
    when it cannot, so a case that asserts a completed cleanup inherited the host's other work. The
    read resolves two names in retirement's own module, `process_listing_command` and `run_command`;
    both are bound here, so the listing is answered without looking for `ps` or listing this host,
    and every importer sees an empty listing — `retention/apply.py` imports `process_commands`
    itself, the rest call it through the module. The rule that goes with it: a case that needs the
    real table must carry `host_process_table`, because an unmarked case now passes on the empty
    listing whether or not it depends on that table. A case marked `host_process_table` keeps the
    product's own call.
    """
    # The case's own decorators, not one it inherits: `own_markers` holds only what the case itself
    # carries, while `get_closest_marker` also answers a `pytestmark` on the module or the class, so
    # one line at the top of a file would un-bind the host table for every case in it, with no case
    # having asked to read the host. Marking is a case's own decision, which is what the pinning
    # test counts and what the seven real readers in `test_retirement.py`,
    # `test_retirement_listing.py` and `test_exit.py` each carry.
    if not any(mark.name == "host_process_table" for mark in request.node.own_markers):
        monkeypatch.setattr(retirement_runtime, "process_listing_command", _no_listing_command)
        monkeypatch.setattr(retirement_runtime, "run_command", _no_command_output)
    git_template = tmp_path / "empty-git-template"
    git_template.mkdir(parents=True, exist_ok=True)
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "ETHOS Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.invalid")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    count = int(os.environ.get("GIT_CONFIG_COUNT", "0"))
    entries = [
        (os.environ[f"GIT_CONFIG_KEY_{index}"], os.environ[f"GIT_CONFIG_VALUE_{index}"])
        for index in range(count)
    ]
    declared = {key for key, _value in entries}
    entries.extend(
        (key, value)
        for key, value in (("init.templateDir", git_template.as_posix()), *GIT_ISOLATION)
        if key not in declared
    )
    monkeypatch.setenv("GIT_CONFIG_COUNT", str(len(entries)))
    for index, (key, value) in enumerate(entries):
        monkeypatch.setenv(f"GIT_CONFIG_KEY_{index}", key)
        monkeypatch.setenv(f"GIT_CONFIG_VALUE_{index}", value)
    monkeypatch.setenv("GIT_TERMINAL_PROMPT", "0")
    monkeypatch.setenv("OPENSPEC_TELEMETRY", "0")
    monkeypatch.setenv("OPENSPEC_NO_UPDATE_CHECK", "1")
    monkeypatch.setenv("ETHOS_ACTOR", "agent:test:case:agent-test")
    monkeypatch.setattr(holder_identity, "native_lineage", _hermetic_native_lineage)
    # Runtimes that product code pins during a test stay in that test's own host store, while
    # Mise keeps the data directory, and so the installed tool supply, it resolved before.
    if not os.environ.get("MISE_DATA_DIR"):
        shared = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local/share")
        monkeypatch.setenv("MISE_DATA_DIR", str(Path(shared) / "mise"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "user-data"))
    # What mise loads or trusts during a test is recorded with that test, not for the host. As on
    # a host that uses mise, the state directory exists before native mise first reads it.
    (tmp_path / "user-state").mkdir(exist_ok=True)
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "user-state"))
    # Fixture full proofs keep their per-repository slot but never wait on the test host's load.
    monkeypatch.setenv("ETHOS_PROOF_HOST_LOAD_LIMIT", "0")
    # A peer read that exits non-zero is read again as in production, without waiting its pause.
    monkeypatch.setattr(publication_observation, "sleep", lambda _seconds: None)
    # A proof that runs this suite is itself admitted and exports its admission to its gates; no
    # test inherits it, and a test that needs an admission sets one.
    for name in (host_admission.ADMISSION_ENV, host_admission.CPU_CAP):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.delenv("ETHOS_CHANGE", raising=False)
    monkeypatch.delenv("ETHOS_CI_SUPPLY_MANIFEST", raising=False)
    # Commands a case runs cannot write into the attempt's report root.
    monkeypatch.delenv("ETHOS_NATIVE_OUTPUT_DIR", raising=False)


@pytest.fixture(scope="session", autouse=True)
def _temporary_root_outside_repositories(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    """Stop the session before any test when its temporary root sits inside a repository."""
    if refusal := work_tree_refusal(tmp_path_factory.getbasetemp()):
        pytest.exit(refusal, returncode=pytest.ExitCode.USAGE_ERROR)
