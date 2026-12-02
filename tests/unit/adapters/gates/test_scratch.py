"""A declared command names the scratch directory of its attempt with `{scratch}`."""

from __future__ import annotations

import gc
import json
import sys
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING
from zipfile import ZipFile

import pytest

import ethos.adapters.gates.code_quality as code_quality
import ethos.adapters.gates.configuration as gate_configuration
import ethos.adapters.gates.javascript.execution as node_execution
import ethos.adapters.gates.native.attempt as native_attempts
import ethos.adapters.gates.python_quality as python_quality
import ethos.adapters.gates.scratch as scratch
import ethos.adapters.gates.tool as gate_tool
from ethos.adapters.actor import ACTOR_VARIABLE
from ethos.adapters.gates.host_admission import ADMISSION_ENV
from ethos.adapters.gates.host_work import work_owner
from ethos.adapters.gates.native.attempt import gate_attempt
from ethos.adapters.gates.native.attempt import retained_execution
from ethos.adapters.gates.native.evidence import native_report
from ethos.adapters.gates.runner import ActionRunResult
from ethos.adapters.gates.runner import LocalGateRunner
from ethos.adapters.gates.runner import run_gate_graph
from ethos.adapters.gates.verification import NativeEvidence
from ethos.adapters.gates.verification import NativeExecution
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.repo.git import run_git
from ethos.contracts.gates import Gate
from ethos.contracts.plan import PlanNode
from ethos.repository.policy.code_subjects import CodeSubject
from ethos.repository.policy.gates import gate_execution_identity
from ethos.repository.policy.schema import validate_schema_instance
from tests.support.governed_repository import init_git_repo
from tests.support.subprocesses import completed

if TYPE_CHECKING:
    from collections.abc import Callable

_WRITE = "import sys; open(sys.argv[1] + '/made', 'w').write('made'); print(sys.argv[1])"
_READ = "import sys; print(sys.argv[1], open(sys.argv[1] + '/made').read())"
_SHOW = "import json, os, sys; print(json.dumps([sys.argv[1:], os.getcwd(), sorted(os.environ)]))"


def _gate(name: str, script: str, argument: str, *depends_on: str) -> Gate:
    command = (sys.executable, "-c", script, argument)
    return Gate(
        id=name,
        kind="check",
        command=command,
        depends_on=depends_on,
        trust_bearing=True,
    )


def _attempt(repo: Path, runner: LocalGateRunner, *gates: Gate) -> dict[str, ActionRunResult]:
    nodes = tuple(
        PlanNode(
            id=gate.id,
            kind="check",
            command=gate_execution_identity(gate),
            depends_on=gate.depends_on,
        )
        for gate in gates
    )
    registry = {gate.id: gate for gate in gates}
    results = run_gate_graph(runner, nodes, registry, root=repo, capacity=1, parallel=False)
    return {result.action_id: result for result in results}


def test_the_commands_of_one_attempt_share_a_marked_scratch_outside_the_lane(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One command's file is another's input; the lane holds nothing; it ends with the runner."""
    monkeypatch.setenv(ADMISSION_ENV, "ticket")
    monkeypatch.setenv(ACTOR_VARIABLE, "agent/scratch")
    repo = init_git_repo(tmp_path / "repo")
    write, read = (
        _gate("write", _WRITE, "{scratch}"),
        _gate("read", _READ, "{scratch}", "write"),
    )
    runner = LocalGateRunner()

    results = _attempt(repo, runner, write, read)

    assert [results[name].verdict for name in ("write", "read")] == ["pass", "pass"]
    made = Path(results["write"].stdout.strip())
    assert results["read"].stdout.split() == [str(made), "made"]
    assert made.is_dir()
    assert not made.resolve().is_relative_to(repo.resolve())
    assert work_owner(made.parent) == "agent/scratch"
    assert run_git(repo, "status", "--porcelain").stdout == ""
    assert results["write"].command == gate_execution_identity(write)
    assert "{scratch}" in results["write"].command
    del runner
    gc.collect()
    assert not made.parent.exists()


def test_the_scratch_of_a_failing_gate_ends_with_its_runner(tmp_path: Path) -> None:
    """A gate that fails keeps its scratch no longer than one that passes."""
    repo = init_git_repo(tmp_path / "repo")
    runner = LocalGateRunner()

    result = _attempt(repo, runner, _gate("fail", _WRITE + "; sys.exit(3)", "{scratch}"))["fail"]

    made = Path(result.stdout.strip())
    assert (result.verdict, result.exit_code, made.is_dir()) == ("block", 3, True)
    del runner
    gc.collect()
    assert not made.parent.exists()


def test_two_attempts_of_one_gate_have_equal_identities(tmp_path: Path) -> None:
    """The identity keeps the placeholder, so it does not follow an attempt's directory."""
    repo = init_git_repo(tmp_path / "repo")
    gate = _gate("write", _WRITE, "{scratch}")

    first, second = (_attempt(repo, LocalGateRunner(), gate)["write"] for _ in range(2))

    assert first.command == second.command
    assert (first.verdict, second.verdict) == ("pass", "pass")
    assert first.stdout != second.stdout


def test_a_maker_that_is_refused_before_it_opens_makes_no_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A gate refused before its maker reaches the directory makes no root, as decision 1 asks."""
    repo = init_git_repo(tmp_path / "repo")
    # Every temporary directory is made under this root, so its listing shows whether a root was
    # made however the product makes one.
    made = tmp_path / "temporary"
    made.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(made))
    # A refusal that both makers raise before they open their directory: nothing to observe.
    monkeypatch.setattr(native_attempts, "observe_quality_subjects", _refuse)
    monkeypatch.setattr(node_execution, "current_tracked_head", lambda _root: "")
    # A live, weak-referenceable attempt, as the runner is, so that a root made here would really
    # be made; the recorder shows whether either maker resolved it before its directory.
    runner = LocalGateRunner()
    asked: list[Path] = []

    def attempt_root() -> Path:
        asked.append(scratch.attempt_root(runner))
        return asked[-1]

    with pytest.raises((ValueError, ProcessExecutionError)):
        native_attempts.native_attempt(
            repo,
            Gate(
                id="native",
                kind="test",
                command=("tool",),
                native_outputs=({"path": "report.xml", "format": "junit-xml"},),
            ),
            ("tool",),
            timeout=30,
            attempt_root=attempt_root,
        )
    with (
        pytest.raises(ProcessExecutionError),
        node_execution.command_observation(
            repo, ("node", "--test"), "node", attempt_root=attempt_root
        ),
    ):
        pass

    assert not asked, "a refused maker resolved its root before opening its directory"
    assert not list(made.glob("ethos-proof-scratch-*"))


def _refuse(*_words: object, **_options: object) -> tuple[str, tuple[CodeSubject, ...]]:
    """Stand in for a source observation that refuses its gate before any maker runs."""
    message = "source_head_missing"
    raise ValueError(message)


def test_a_command_without_the_placeholder_is_launched_as_before(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Its arguments, working directory and environment names are the launcher's own."""
    repo = init_git_repo(tmp_path / "repo")
    gate, runner = _gate("show", _SHOW, "plain"), LocalGateRunner()
    # Every temporary directory of the two attempts is made under this root, so its listing
    # shows whether the run made a scratch, however the product makes one.
    made = tmp_path / "temporary"
    made.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(made))
    direct, _evidence = gate_attempt(repo, gate, gate.command, timeout=30)

    result = _attempt(repo, runner, gate)["show"]

    assert not list(made.glob("ethos-proof-scratch-*"))
    assert scratch.bind_scratch(runner, gate.command) == (gate.command, "")
    arguments, directory, names = json.loads(result.stdout)
    assert [arguments, names] == [["plain"], json.loads(direct.stdout)[2]]
    assert Path(directory).resolve() == repo.resolve()


def _native(repo: Path, recorded: str, launched: str) -> NativeExecution:
    """Return a native execution whose evidence records one scratch and whose launch named one."""
    gate = Gate(
        id="native",
        kind="test",
        command=("tool", "{scratch}/in", "{native_output}/report.xml"),
        verification_providers=("ethos.adapters.gates.code_quality:behavior_report",),
        native_outputs=({"path": "report.xml", "format": "junit-xml", "sessions": ("tests",)},),
        trust_bearing=True,
    )
    evidence = NativeEvidence(
        gate=gate,
        head="head",
        tree="tree",
        subjects=(),
        output_root="out",
        outputs=((gate.native_outputs[0], b""),),
        gaps=(),
        artifact="artifact",
        scratch=recorded,
    )
    argv = ("tool", f"{launched}/in", "out/report.xml")
    identity = gate_execution_identity(gate)
    return NativeExecution(
        identity, argv, repo.resolve(), 0, "", "", executable="tool", evidence=evidence
    )


@pytest.mark.parametrize("recorded", ["{0}/made", "{0}/other", "", "made"])
def test_native_evidence_binds_the_scratch_of_its_launch(tmp_path: Path, recorded: str) -> None:
    """Custody accepts the recorded absolute scratch in the placeholder's place, nothing else."""
    repo = init_git_repo(tmp_path / "repo")
    launched = recorded.replace("other", "made").format(tmp_path)
    execution = _native(repo, recorded.format(tmp_path), launched)

    with pytest.raises((ValueError, ProcessExecutionError)) as refused:
        native_report(repo, execution, "behavior", language="javascript")

    assert ("native_selection_invalid" in str(refused.value)) is (recorded != "{0}/made")


def test_the_retained_receipt_records_the_scratch_of_its_launch(tmp_path: Path) -> None:
    """The receipt keeps the scratch beside the output root that the launched arguments name."""
    kept = retained_execution(_native(init_git_repo(tmp_path / "repo"), "made", "made")).evidence

    assert kept is not None
    with ZipFile(kept.artifact) as archive:
        receipt = json.loads(archive.read("execution.json"))
    assert (receipt["scratch"], receipt["output_root"]) == ("made", "out")


def test_the_owner_mark_reaches_a_scratch_first_named_before_the_ticket(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A readiness gate names the scratch before the run holds its ticket; a later one marks it."""
    monkeypatch.delenv(ADMISSION_ENV, raising=False)
    monkeypatch.setenv(ACTOR_VARIABLE, "agent/scratch")
    runner = LocalGateRunner()
    first = Path(scratch.bind_scratch(runner, ("tool", "{scratch}"))[1])
    assert work_owner(first.parent) == ""
    monkeypatch.setenv(ADMISSION_ENV, "ticket")

    second = Path(scratch.bind_scratch(runner, ("tool", "{scratch}"))[1])

    assert (second, work_owner(second.parent)) == (first, "agent/scratch")


def test_the_gate_schema_admits_a_command_that_names_the_scratch() -> None:
    gate = Gate(id="build", kind="check", command=("tool", "--out", "{scratch}/dist"))

    assert validate_schema_instance("gate.schema.json", gate.to_dict())["verdict"] == "pass"


# The six makers under `src/ethos/adapters/gates` that make a directory of their own, and one
# drive each through its public entry point, with every tool, Git read and report reader
# replaced. A drive given the attempt's root passes it as the maker's parent; a drive given none
# passes nothing, so the maker keeps the temporary root.
def _prose(
    repo: Path, monkeypatch: pytest.MonkeyPatch, *, attempt_root: Callable[[], Path] | None
) -> None:
    policy = repo / "codespell.toml"
    policy.write_text('[tool.codespell]\nbuiltin = "clear"\n', encoding="utf-8")
    (repo / "guide.md").write_text("# Guide\n", encoding="utf-8")
    monkeypatch.setattr(gate_tool, "_markdown_files", lambda _root: ["guide.md"])
    monkeypatch.setattr(gate_tool, "native_configurations", lambda _root, _tool, _shared: (policy,))
    monkeypatch.setattr(
        gate_tool.native_inputs,
        "authored_text_report",
        lambda _root, _files: {"required_gaps": []},
    )
    # The real Vale leg runs, so its forwarding of the root is exercised; only its tool is faked.
    monkeypatch.setattr(gate_tool, "resolve_native_tool", lambda _name: Path("/vale"))
    monkeypatch.setattr(
        gate_tool,
        "quality_tool_report",
        lambda **words: {
            "id": words["gate_id"],
            "verdict": "pass",
            "state": "passed",
            "required_gaps": [],
            "stdout": "",
            "stderr": "0",
        },
    )
    gate_tool.prose_report(repo, attempt_root=attempt_root)


def _vale_configuration(
    repo: Path, monkeypatch: pytest.MonkeyPatch, *, attempt_root: Callable[[], Path] | None
) -> None:
    styles = (repo / "docs" / "styles").resolve()
    monkeypatch.setattr(
        gate_configuration,
        "_candidate_paths",
        lambda _root, _paths: {
            "toml": (),
            "json": (),
            "yaml": (),
            "ini": (),
            "vale": (repo / "docs" / "styles" / "A",),
        },
    )
    monkeypatch.setattr(gate_configuration, "resolve_native_tool", lambda _name: Path("/vale"))
    # `ls-config` must parse; a vocabulary the configuration omits is then compiled in a
    # directory of its own, which is the maker this drive reaches.
    monkeypatch.setattr(
        gate_configuration,
        "run_command",
        lambda _root, _command, **_words: completed('{"Vocab": []}'),
    )
    monkeypatch.setattr(
        gate_configuration, "_vale_vocabulary_directories", lambda _configuration: {"A": styles}
    )
    gate_configuration.configuration_report(repo, attempt_root=attempt_root)


def _node_command(
    repo: Path, monkeypatch: pytest.MonkeyPatch, *, attempt_root: Callable[[], Path] | None
) -> None:
    monkeypatch.setattr(node_execution, "run_git", lambda _root, *_words, **_options: completed())
    monkeypatch.setattr(node_execution, "current_tracked_head", lambda _root: "head")
    monkeypatch.setattr(node_execution, "current_tree", lambda _root, _head: "tree")
    with node_execution.command_observation(
        repo, ("node", "--test"), "node", attempt_root=attempt_root
    ):
        pass


def _go_coverage(
    repo: Path, monkeypatch: pytest.MonkeyPatch, *, attempt_root: Callable[[], Path] | None
) -> None:
    (repo / "go.mod").write_text("module example\n", encoding="utf-8")
    subjects = (
        CodeSubject(path="main.go", language="go", is_test=False),
        CodeSubject(path="main_test.go", language="go", is_test=True),
    )
    monkeypatch.setattr(
        code_quality, "observe_quality_subjects", lambda _root, **_words: ("tree", subjects)
    )
    monkeypatch.setattr(code_quality, "_native_environment", lambda _root, _scope: {})
    monkeypatch.setattr(code_quality, "_go_packages", lambda _root, _native: [{}])
    monkeypatch.setattr(
        code_quality, "_go_package_identity", lambda _root, _package: (Path(), "example")
    )
    monkeypatch.setattr(
        code_quality,
        "_go_file_names",
        lambda _package, key: ["main.go"] if key == "GoFiles" else [],
    )

    def run_go(_root: Path, arguments: tuple[str, ...], _native: dict[str, str]) -> object:
        Path(arguments[3].removeprefix("-coverprofile=")).write_text(
            "mode: set\nexample/main.go:1.1,2.2 3 1\n", encoding="utf-8"
        )
        return completed('{"Action": "pass", "Test": "TestMain"}\n')

    monkeypatch.setattr(code_quality, "_run_go", run_go)
    code_quality.behavior_report(repo, attempt_root=attempt_root)


def _native_gate(
    repo: Path, monkeypatch: pytest.MonkeyPatch, *, attempt_root: Callable[[], Path] | None
) -> None:
    monkeypatch.setattr(
        native_attempts, "observe_quality_subjects", lambda _root, **_words: ("tree", ())
    )
    monkeypatch.setattr(native_attempts, "current_tracked_head", lambda _root: "head")
    monkeypatch.setattr(native_attempts, "run_git", lambda _root, *_words, **_options: completed())
    monkeypatch.setattr(
        native_attempts, "run_command", lambda _root, _command, **_words: completed()
    )
    gate = Gate(id="native", kind="test", command=("tool",))
    native_attempts.native_attempt(repo, gate, ("tool",), timeout=30, attempt_root=attempt_root)


def _python_behavior(
    repo: Path, monkeypatch: pytest.MonkeyPatch, *, attempt_root: Callable[[], Path] | None
) -> None:
    monkeypatch.setattr(
        python_quality, "observe_quality_subjects", lambda _root, **_words: ("tree", ())
    )
    monkeypatch.setattr(
        python_quality,
        "_behavior_scope",
        lambda _root, _subjects: (("a.py",), ("a_test.py",)),
    )
    monkeypatch.setattr(python_quality, "mark_ticket_scratch", lambda _output, **_words: None)
    monkeypatch.setattr(
        python_quality, "_behavior_evidence", lambda _root, **_words: {"verdict": "pass"}
    )
    python_quality.behavior_report(repo, attempt_root=attempt_root)


_MAKERS: dict[str, Callable[..., None]] = {
    "prose": _prose,
    "vale-configuration": _vale_configuration,
    "node-command": _node_command,
    "go-coverage": _go_coverage,
    "native-gate": _native_gate,
    "python-behavior": _python_behavior,
}


@pytest.mark.parametrize("maker", sorted(_MAKERS))
@pytest.mark.parametrize("parent", ["attempt", "temporary"])
def test_each_scratch_maker_takes_the_attempt_root_or_the_temporary_root(
    tmp_path: Path, maker: str, parent: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Six makers put their directory under the attempt's root, and under the temporary one else."""
    made: list[str] = []

    def recording(*words: object, **options: object) -> str:
        directory = real(*words, **options)
        made.append(directory)
        return directory

    # `TemporaryDirectory` resolves `mkdtemp` inside `tempfile`; `python_quality` binds the name
    # itself, so that module needs the recorder too.
    real = tempfile.mkdtemp
    for module in (tempfile, python_quality):
        monkeypatch.setattr(module, "mkdtemp", recording)
    repo = init_git_repo(tmp_path / "repo")
    runner = LocalGateRunner()
    attempt_root = Path(scratch.bind_scratch(runner, ("tool", "{scratch}"))[1]).parent
    # Only the maker's own directories are recorded; the fixture made its own above.
    made.clear()

    _MAKERS[maker](
        repo, monkeypatch, attempt_root=(lambda: attempt_root) if parent == "attempt" else None
    )

    assert made, "the maker made no directory"
    expected = attempt_root if parent == "attempt" else Path(tempfile.gettempdir())
    assert all(Path(directory).is_relative_to(expected) for directory in made), made
    if parent != "attempt":
        assert not any(Path(directory).is_relative_to(attempt_root) for directory in made)
