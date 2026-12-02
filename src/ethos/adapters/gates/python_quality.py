"""Product-owned native Python quality adapters for adopted repositories."""

from __future__ import annotations

import json
import os
import platform
import shutil
import stat
import subprocess
import sys
import time
import tomllib
from contextlib import ExitStack
from contextlib import suppress
from functools import partial
from pathlib import Path
from tempfile import mkdtemp
from typing import TYPE_CHECKING
from typing import cast

from packaging.specifiers import InvalidSpecifier
from packaging.specifiers import SpecifierSet
from uv import find_uv_bin

import ethos.adapters.gates.scratch as scratch
from ethos.adapters.gates.host_work import mark_ticket_scratch
from ethos.adapters.gates.native.evidence import native_report
from ethos.adapters.gates.python_target import compatibility_target
from ethos.adapters.gates.verification import NativeExecution
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.process import run_command
from ethos.adapters.repo.gate_policy import observe_quality_subjects
from ethos.adapters.repo.runtime.filesystem import remove_owned_path
from ethos.adapters.repo.runtime.interpreter import PYTHON_FLAGS
from ethos.adapters.repo.runtime.materialization.native_supply import prepared_tool_directories
from ethos.adapters.toolchain.mise import MISE_ENVIRONMENT_PREFIXES
from ethos.adapters.toolchain.mise import locked_environment
from ethos.adapters.toolchain.mise import locked_tool
from ethos.adapters.toolchain.mise import repository_mise_files
from ethos.repository.paradigm.parameters import seconds
from ethos.repository.policy.quality.pytest import pytest_report
from ethos.repository.policy.quality.tool_configuration import NATIVE_TOOL_LOCATIONS
from ethos.repository.policy.quality_reports import coverage_below_floor
from ethos.repository.policy.quality_reports import coverage_report
from ethos.repository.policy.quality_reports import junit_stream_report
from ethos.repository.policy.quality_reports import unproven

if TYPE_CHECKING:
    from ethos.adapters.gates.python_target import PythonTarget
    from ethos.repository.policy.code_subjects import CodeSubject

# The shared formatter width of governed repositories; isolation keeps it product-owned.
_FLEET_LINE_LENGTH = 100
# The test run's bound when its gate declares none.


def _native_fields(execution: NativeExecution) -> dict[str, object]:
    """Retain the original attempt independently of the provider verdict."""
    return {
        "command": list(execution.argv),
        "cwd": str(execution.cwd),
        "executable": execution.executable,
        "exit_code": execution.exit_code,
        "stdout": execution.stdout,
        "stderr": execution.stderr,
    }


def _static_execution(
    root: Path, paths: tuple[str, ...], target: PythonTarget, execution: NativeExecution | None
) -> NativeExecution:
    """Select the native isolated command before execution or same-attempt consumption.

    Isolation keeps the product's rule floor; the explicit target and import style keep the
    subject's declared values rather than the checker's defaults.
    """
    command = (
        sys.executable,
        *PYTHON_FLAGS,
        "-m",
        "ruff",
        "check",
        "--isolated",
        "--no-cache",
        "--ignore-noqa",
        "--output-format",
        "json",
        "--line-length",
        str(_FLEET_LINE_LENGTH),
        "--target-version",
        target.version,
        *(part for override in target.import_style for part in ("--config", override)),
        "--select",
        "E,F,B,I,UP",
        *paths,
    )
    if execution is None:
        result = run_command(root, command, remove_env=("PYTHONPATH",))
        return NativeExecution(
            declared_identity=command,
            argv=command,
            cwd=root.resolve(),
            exit_code=result.returncode,
            stdout=result.stdout,
            stderr=result.stderr,
            executable=str(Path(sys.executable).absolute()),
        )
    if execution.cwd != root.resolve() or execution.argv[1:] != command[1:]:
        message = "python_native_selection_invalid"
        raise ValueError(message)
    if (
        not execution.executable
        or Path(execution.executable).absolute() != Path(sys.executable).absolute()
    ):
        message = "python_native_toolchain_unbound"
        raise ValueError(message)
    return execution


def _static_diagnostics(execution: NativeExecution) -> None:
    """Require readable native findings, clean exit and no stderr diagnostics."""
    try:
        findings = json.loads(execution.stdout)
    except (TypeError, json.JSONDecodeError) as error:
        message = "report_invalid"
        raise ValueError(message) from error
    if not isinstance(findings, list) or any(not isinstance(item, dict) for item in findings):
        message = "report_invalid"
        raise ValueError(message)
    if execution.exit_code or execution.stderr or findings:
        message = "diagnostics"
        raise ValueError(message)


def static_report(root: Path, *, execution: NativeExecution | None = None) -> dict[str, object]:
    """Qualify one isolated product-pinned Ruff attempt at the subjects' declared target."""
    native = _native_fields(execution) if execution is not None else {}
    try:
        if execution is not None and execution.evidence is not None:
            return native_report(root, execution, "static-analysis", language="python")
        tree, subjects = observe_quality_subjects(root, language="python")
        paths = tuple(subject.path for subject in subjects)
        authored = tuple(subject.path for subject in subjects if subject.requires_authored_analysis)
        artifacts = tuple(
            subject.path for subject in subjects if not subject.requires_authored_analysis
        )
        target = compatibility_target(root, tree, authored) if authored else None
        if target is not None:
            execution = _static_execution(root, authored, target, execution)
            native = _native_fields(execution)
        elif execution is not None:
            return {**unproven("static", "python_native_selection_invalid"), "native": native}
        observe_quality_subjects(root, language="python", expected_tree=tree)
        if execution is not None:
            _static_diagnostics(execution)
    except (OSError, ValueError, ProcessExecutionError, subprocess.TimeoutExpired) as error:
        reason = (
            str(error)
            if isinstance(error, ValueError)
            else f"tool_unavailable:{type(error).__name__}"
        )
        return {**unproven("static", reason), "native": native}
    return {
        "verdict": "pass",
        "state": "verified",
        "required_gaps": [],
        "native": native,
        "quality_evidence": {
            "axis": "static-analysis",
            "source_tree": tree,
            "selected_paths": list(paths),
            **(
                {"authored_paths": list(authored), "artifact_paths": list(artifacts)}
                if artifacts
                else {}
            ),
            **({"python_target": target.evidence()} if target is not None else {}),
        },
    }


def _behavior_scope(
    root: Path, subjects: tuple[CodeSubject, ...]
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Select production and test subjects from the common code classifier."""
    source = tuple(subject.path for subject in subjects if subject.requires_behavior)
    tests = tuple(subject.path for subject in subjects if subject.is_test)
    if not source or not tests:
        message = "scope_unrecognized"
        raise ValueError(message)
    if not (root / "pyproject.toml").is_file() or not (root / "uv.lock").is_file():
        message = "locked_toolchain_missing"
        raise ValueError(message)
    return source, tests


def _interpreter_pin(root: Path) -> tuple[str, ...]:
    """Pin the runtime interpreter only where the project's requires-python admits it.

    Otherwise uv, the project's own toolchain owner, selects an installed interpreter
    that the project declares.
    """
    try:
        project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, tomllib.TOMLDecodeError):
        return ()
    section = project.get("project")
    declared = section.get("requires-python") if isinstance(section, dict) else None
    if isinstance(declared, str):
        try:
            if platform.python_version() not in SpecifierSet(declared):
                return ()
        except InvalidSpecifier:
            return ()
    return ("--python", sys.executable)


def _native_configuration(root: Path) -> tuple[str, ...]:
    """Apply the paradigm pytest and coverage carriers that the repository declares."""
    tests, coverage = (root / NATIVE_TOOL_LOCATIONS[tool] for tool in ("pytest", "coverage"))
    return (
        *(("-c", str(tests), f"--rootdir={root}") if tests.is_file() else ()),
        *(("--cov", f"--cov-config={coverage}") if coverage.is_file() else ("--cov=.",)),
    )


def _behavior_gap(
    root: Path,
    measured: dict[str, object],
    observed: dict[str, object],
    *,
    source: tuple[str, ...],
    event_text: str,
    failed: bool,
    leg: bool,
) -> str:
    """Name what a measured run fails, or nothing; a run short of the floor names the floor.

    A leg decides no floor, so its failed run names its tests.
    """
    files = cast("dict[str, dict[str, int]]", measured["files"])
    if any(name not in files for name in source):
        return "coverage_scope_incomplete"
    if any(files[name]["lines"] > 0 and files[name]["hit_lines"] == 0 for name in source):
        return "source_unexercised"
    if measured["covered"] == 0 or pytest_report(event_text).tests_failed:
        return "tests_failed"
    if not failed:
        return ""
    floor = None if leg else _coverage_floor(root)
    if floor is None:
        return "tests_failed"
    observed["floor"] = {"fail_under": floor[0], "precision": floor[1]}
    below = coverage_below_floor(cast("float", measured["combined_percent"]), *floor)
    return "coverage_below_floor" if below else "tests_failed"


def _coverage_floor(root: Path) -> tuple[float, int] | None:
    """Return the floor and precision that the repository's coverage carrier declares."""
    carrier = root / NATIVE_TOOL_LOCATIONS["coverage"]
    try:
        report = tomllib.loads(carrier.read_text(encoding="utf-8"))["tool"]["coverage"]["report"]
        return float(report["fail_under"]), int(report.get("precision", 0))
    except (OSError, KeyError, TypeError, ValueError, tomllib.TOMLDecodeError):
        return None


def refresh_access_times(environment: Path) -> None:
    """Give every file and directory of an attempt's environment an access time from now.

    A host cleaner may remove temporary files not accessed for days, and an installed file keeps
    its package cache's old times, which later reads do not renew. Modification times stay as they
    are, and symlinks are never followed, so nothing outside the scratch changes.
    """
    now = time.time_ns()
    for directory, _subdirectories, files in os.walk(environment, followlinks=False):
        for path in (Path(directory), *(Path(directory, name) for name in files)):
            with suppress(OSError):
                status = path.lstat()
                if not stat.S_ISLNK(status.st_mode):
                    os.utime(path, ns=(now, status.st_mtime_ns))


def _locked_uv(
    root: Path, mise_files: dict[str, str] | None, scope: ExitStack, environment: dict[str, str]
) -> tuple[dict[str, str], str, tuple[str, ...]]:
    """Select uv and its interpreter pin, entering mise's locked environment if one is declared."""
    if mise_files is None:
        return environment, find_uv_bin(), _interpreter_pin(root)
    # Tests reach the native tools ETHOS prepared outside mise, never the caller's PATH.
    prepared = prepared_tool_directories(root)
    locked = scope.enter_context(locked_environment(root, mise_files, prepared=prepared))
    pin = ("--python", str(locked_tool(root, "python", files=mise_files)))
    return {**locked, **environment}, str(locked_tool(root, "uv", files=mise_files)), pin


def _leg_selection(pin: tuple[str, ...], *, leg: bool) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return the interpreter pin and the floor option: a leg's caller, and no floor to fail.

    A leg names its caller whatever the project admits: uv then refuses the sync of an
    interpreter outside the project's range, and never runs the suite on another one.
    """
    return (("--python", sys.executable), ("--cov-fail-under=0",)) if leg else (pin, ())


def _behavior_evidence(
    root: Path,
    *,
    output: Path,
    source: tuple[str, ...],
    tests: tuple[str, ...],
    bindable: tuple[str, ...],
    timeout_seconds: float | None,
    leg: bool,
) -> dict[str, object]:
    """Run pytest once in its scratch, copy its reports to a named native root, judge its own."""
    with ExitStack() as scope:
        reports = output / "reports"
        junit = reports / "pytest/junit.xml"
        events = reports / "pytest/events.jsonl"
        coverage = reports / "coverage/coverage.xml"
        junit.parent.mkdir(parents=True)
        coverage.parent.mkdir(parents=True)
        targets = tuple(sorted({path.partition("/")[0] for path in tests}))
        mise_files = repository_mise_files(root)
        environment = {
            "COVERAGE_FILE": str(output / ".coverage"),
            "UV_PROJECT_ENVIRONMENT": str(output / "venv"),
            "ETHOS_NATIVE_OUTPUT_DIR": str(reports),
            "PYTHONPYCACHEPREFIX": str(output / "pycache"),
            "HYPOTHESIS_STORAGE_DIRECTORY": str(output / "hypothesis"),
        }
        environment, uv, pin = _locked_uv(root, mise_files, scope, environment)
        pin, unfloored = _leg_selection(pin, leg=leg)
        # The environment is synced first, so its files can carry this attempt's access times.
        sync = (uv, "sync", "--locked", "--offline", *pin)
        command = (
            uv,
            "run",
            "--no-sync",
            "--offline",
            *pin,
            "python",
            "-m",
            "pytest",
            "-q",
            "-W",
            "error",
            "-o",
            f"cache_dir={output / 'pytest-cache'}",
            f"--basetemp={output / 'pytest'}",
            f"--junitxml={junit}",
            f"--report-log={events}",
            *_native_configuration(root),
            "--cov-branch",
            f"--cov-report=xml:{coverage}",
            *unfloored,
            *targets,
        )
        removed = (
            "VIRTUAL_ENV",
            "UV_PROJECT_ENVIRONMENT",
            "PYTHONPATH",
            "PYTEST_ADDOPTS",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD",
        )
        native = partial(
            run_command,
            root,
            timeout=seconds("gate", timeout_seconds),
            env=environment,
            remove_env=removed,
            remove_env_prefixes=MISE_ENVIRONMENT_PREFIXES,
        )
        synced = native(sync)
        if synced.returncode:
            execution = NativeExecution(
                sync, sync, root, synced.returncode, synced.stdout, synced.stderr, executable=uv
            )
            return {
                "native": _native_fields(execution),
                **unproven("behavior", "test_environment_sync_failed"),
            }
        refresh_access_times(output / "venv")
        result = native(command)
        evidence: dict[str, object] = {
            "native": _native_fields(
                NativeExecution(
                    command,
                    command,
                    root,
                    result.returncode,
                    result.stdout,
                    result.stderr,
                    executable=command[0],
                )
            )
        }
        try:
            if native_root := os.environ.get("ETHOS_NATIVE_OUTPUT_DIR"):
                shutil.copytree(reports, native_root, symlinks=True, dirs_exist_ok=True)
            missing = next(
                (
                    name
                    for name, path in (("test_report", junit), ("test_event_report", events))
                    if not path.is_file()
                ),
                "",
            )
            if missing:
                reason = "test_command_failed" if result.returncode else f"{missing}_missing"
                return {**evidence, **unproven("behavior", reason)}
            event_text = events.read_text(encoding="utf-8")
            counts, failed = junit_stream_report(
                junit.read_text(encoding="utf-8"), pytest_events=event_text
            )
            evidence["tests"] = counts
            if not coverage.is_file():
                reason = "test_command_failed" if result.returncode else "coverage_report_missing"
                return {**evidence, **unproven("behavior", reason)}
            measured = coverage_report(
                coverage,
                include_files=True,
                repository_root=root.resolve(),
                source_paths=bindable,
            )
            observed = {key: value for key, value in measured.items() if key != "files"}
            evidence["coverage"] = observed
            reason = _behavior_gap(
                root,
                measured,
                observed,
                source=source,
                event_text=event_text,
                failed=failed or bool(result.returncode),
                leg=leg,
            )
            if reason:
                return {**evidence, **unproven("behavior", reason)}
        except (OSError, TypeError, ValueError, subprocess.TimeoutExpired) as error:
            reason = str(error) if isinstance(error, ValueError) else type(error).__name__
            return {**evidence, **unproven("behavior", reason)}
        return {**evidence, "verdict": "pass", "state": "verified", "required_gaps": []}


def behavior_report(
    root: Path,
    *,
    execution: NativeExecution | None = None,
    timeout_seconds: float | None = None,
    leg: bool = False,
    attempt_root: scratch.ScratchRoot | None = None,
) -> dict[str, object]:
    """Run locked pytest within its gate's bound; verify fresh JUnit and source coverage.

    A leg repeats the suite on its caller's interpreter and records coverage without deciding
    the floor, which the gate's own run decides once for its proof attempt.
    """
    if execution is not None and execution.evidence is None:
        return {
            **unproven("behavior", "python_native_evidence_unavailable"),
            "native": _native_fields(execution),
        }
    evidence: dict[str, object] = {}
    try:
        if execution is not None:
            return native_report(root, execution, "behavior", language="python")
        tree, subjects = observe_quality_subjects(root, language="python")
        source, tests = _behavior_scope(root, subjects)
        # Coverage may measure any committed Python subject; only product source owes coverage.
        bindable = tuple(subject.path for subject in subjects)
        output = Path(mkdtemp(prefix="ethos-python-quality-", dir=scratch.root_of(attempt_root)))
        try:
            mark_ticket_scratch(output, operation="provider.python-behavior")
            evidence = _behavior_evidence(
                root,
                output=output,
                source=source,
                tests=tests,
                bindable=bindable,
                timeout_seconds=timeout_seconds,
                leg=leg,
            )
        finally:
            remove_owned_path(output)
        observe_quality_subjects(root, language="python", expected_tree=tree)
    except ProcessExecutionError as error:
        return {**evidence, **unproven("behavior", error.code), "diagnostics": [error.evidence()]}
    except (
        OSError,
        TypeError,
        ValueError,
        subprocess.TimeoutExpired,
    ) as error:
        reason = str(error) if isinstance(error, ValueError) else type(error).__name__
        return {**evidence, **unproven("behavior", reason)}
    if evidence["verdict"] != "pass":
        return evidence
    return {
        **evidence,
        "quality_evidence": {
            "axis": "behavior",
            "source_tree": tree,
            "selected_paths": list(source),
        },
    }
