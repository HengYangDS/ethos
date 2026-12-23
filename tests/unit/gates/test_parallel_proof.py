"""Behavioral contracts for dependency-ready proof execution."""

import json
import signal
import threading
import time
from contextlib import contextmanager
from contextlib import nullcontext
from datetime import UTC
from datetime import datetime
from time import monotonic
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

import ethos.adapters.gates.proof_slot as proof_slot
import ethos.adapters.gates.runner as gate_runner
import ethos.application.proof.operation as proof_operation
from ethos.adapters.gates.runner import ActionRunResult
from ethos.adapters.process import run_command
from ethos.application.proof.report import summarize_checks
from ethos.contracts.gates import Gate
from ethos.contracts.plan import PlanNode
from ethos.contracts.plan import compile_plan
from ethos.contracts.semantic import Facts
from ethos.repository.policy.gates import ResolvedGatePolicy
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo
from tests.support.registries import repository_registry
from tests.support.semantic import commitment_fixture

if TYPE_CHECKING:
    from pathlib import Path


def _proof_plan(repo, nodes, policy=None):
    """Bind a test graph to its actual immutable repository subject."""
    tree = git(repo, "rev-parse", "HEAD^{tree}")
    commitment = commitment_fixture(id="repository:test", acceptance=("acceptance:fixture",))
    return compile_plan(
        commitment,
        Facts(
            repository=commitment.id,
            head=git(repo, "rev-parse", "HEAD"),
            tree=tree,
            observed_at=datetime.now(UTC),
            values={
                "execution_source": {"worktree": tree, "index": tree},
                **({"gate_ids": tuple(node.id for node in nodes)} if policy else {}),
            },
        ),
        nodes,
        policy=policy.projection if policy else {},
    )


def _graph(dependencies, *, writer="", resource_locks=None, **attributes):
    """Compile each test's explicit topology into consistent node and gate declarations."""
    nodes = tuple(
        PlanNode(id=name, kind="check", command=(name,), depends_on=parents)
        for name, parents in dependencies.items()
    )
    return nodes, {
        node.id: Gate(
            id=node.id,
            kind="test",
            command=node.command,
            writes_files=node.id == writer,
            resource_locks=(resource_locks or {}).get(node.id),
            **attributes,
        )
        for node in nodes
    }


@pytest.mark.parametrize("mode", ["parallel", "interrupted", "dry-run"])
def test_run_plan_checks_executes_ready_checks_concurrently_in_plan_order(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys, mode: str
) -> None:
    repo = init_git_repo(tmp_path / "repo")
    nodes, registry = _graph(
        {"a": (), "b": ("a",) if mode == "interrupted" else ()},
        execution_mode="subprocess",
        trust_bearing=True,
    )
    plan = _proof_plan(repo, nodes)
    barrier = threading.Barrier(2)

    class Runner:
        def run(self, node, _gate, **_context):
            if mode == "parallel":
                barrier.wait(timeout=2)
            if mode == "interrupted" and node.id == "b":
                # A gate's own error is that gate's refusal; only an interrupt stops the run.
                message = "late gate did not complete"
                raise KeyboardInterrupt(message)
            return ActionRunResult(node.id, node.command, "pass", 0, supplier="declared")

    monkeypatch.setattr(
        proof_operation, "resolve_gate_policy", lambda *_a, **_k: SimpleNamespace(registry=registry)
    )
    monkeypatch.setattr(proof_operation, "LocalGateRunner", Runner)

    if mode == "interrupted":
        with pytest.raises(KeyboardInterrupt, match="late gate"):
            proof_operation.run_plan_checks(repo=repo, plan=plan, execute=True, capacity=2)
    else:
        checks, passed = proof_operation.run_plan_checks(
            repo=repo, plan=plan, execute=mode != "dry-run", capacity=2
        )
        assert passed is True
        assert [check["action_id"] for check in checks] == ["a", "b"]
        # A check and its summary carry what the runner named; a planned check names nothing.
        named = "declared" if mode == "parallel" else ""
        assert [check["supplier"] for check in summarize_checks(checks)] == [named, named]
    captured = capsys.readouterr()
    assert captured.out == ""
    events = [json.loads(line) for line in captured.err.splitlines()]
    if mode == "dry-run":
        assert not events
        assert all(check["verdict"] == "unknown" for check in checks)
        assert all(check["duration_seconds"] is None for check in checks)
        return
    assert all(
        event["head"] == plan.facts["head"]
        and event["plan_digest"] == plan.digest
        and event["satisfies_repository_proof"] is False
        for event in events
    )
    finished = [event for event in events if event["event"] == "gate_completed"]
    assert {event["action_id"] for event in finished} == (
        {"a"} if mode == "interrupted" else {"a", "b"}
    )
    assert {event["action_id"] for event in events if event["event"] == "gate_scheduled"} == {
        "a",
        "b",
    }
    assert all(event["verdict"] == "pass" and event["duration_seconds"] >= 0 for event in finished)
    if mode == "interrupted":
        assert [event["event"] for event in events] == [
            "gate_scheduled",
            "gate_completed",
            "gate_scheduled",
        ]
        return

    for check in checks:
        assert isinstance(check["started_after_seconds"], (int, float))
        assert isinstance(check["duration_seconds"], (int, float))
        assert check["started_after_seconds"] >= 0
        assert check["duration_seconds"] >= 0


@pytest.mark.parametrize("domain", [False, "output", None, "source/child", "source"])
@pytest.mark.parametrize(
    ("parallel", "capacity"), [(False, 1), (False, 4), (True, 1), (True, 2), (True, 4)]
)
def test_ready_child_does_not_wait_for_unrelated_slow_reader(
    tmp_path: Path, domain, parallel, capacity
) -> None:
    """Actual resource conflicts alone determine whether a ready child must wait."""
    started = threading.Barrier(2)
    progress = threading.Event()
    release_by = "queued" if domain in {None, "source/child", "source"} else "child"
    order = []
    concurrent = parallel and capacity > 1
    locks = {name: {"source/child": "shared"} for name in ("fast", "slow", "child", "queued")}
    if domain:
        locks["child"] = {str(domain): "exclusive"}
    nodes, gates = _graph(
        {"fast": (), "slow": (), "child": ("fast",), "queued": ("fast",)},
        writer="child" if domain is not False else "",
        resource_locks=locks if domain is not None else None,
    )

    class Runner(gate_runner.LocalGateRunner):
        def run(self, node, gate, *, root):
            calls.append((gate.id, node.id, root))
            if concurrent and node.id in {"fast", "slow"}:
                started.wait(timeout=2)
            if concurrent and node.id == "slow":
                waited.append(progress.wait(timeout=2))
            order.append(node.id)
            if node.id == release_by:
                progress.set()
            return ActionRunResult(node.id, node.command, "pass", 0)

    calls, waited = [], []
    results = gate_runner.run_gate_graph(
        Runner(), nodes, gates, root=tmp_path, capacity=capacity, parallel=parallel
    )
    assert [result.action_id for result in results] == [node.id for node in nodes]
    # The gate seam contains a double's own failure, so its checks run after the graph.
    assert all(result.verdict == "pass" for result in results)
    assert all(gate == node and root == tmp_path for gate, node, root in calls)
    assert all(waited)
    assert not concurrent or order.index(release_by) < order.index("slow")
    assert not concurrent or release_by != "queued" or order.index("slow") < order.index("child")


@pytest.mark.parametrize("verdict", ["block", "unknown", "raise"])
@pytest.mark.parametrize(
    ("execution_kind", "postexecution_dependency"),
    [("test", "unit-architecture"), ("package", "build")],
)
@pytest.mark.parametrize(
    "readiness_gate",
    [
        gate.id
        for gate in repository_registry().proof_gates(full=True)
        if gate.kind not in {"test", "package"} and "unit-architecture" not in gate.depends_on
    ],
)
def test_public_proof_stops_heavy_work_after_readiness_failure(
    monkeypatch, tmp_path, verdict, readiness_gate, execution_kind, postexecution_dependency
):
    """Selected source failures stop public proof without expanding its scope."""
    repo = init_git_repo(tmp_path / "repo")
    declaration = repository_registry()
    selected = tuple(
        gate.model_copy(update={"kind": execution_kind})
        if gate.id == "unit-architecture"
        else gate.model_copy(update={"depends_on": (postexecution_dependency,)})
        if gate.id == "generated-artifacts"
        else gate
        for gate in declaration.proof_gates(full=True)
    )
    declaration = declaration.model_copy(update={"gates": selected})
    policy = ResolvedGatePolicy(declaration, None, selected)
    registry = policy.registry
    nodes = policy.nodes
    plan = _proof_plan(repo, nodes, policy)
    executed = []

    class Runner(gate_runner.LocalGateRunner):
        def run(self, node, gate, *, root):
            calls.append((gate.id, node.id, root))
            executed.append(node.id)
            if verdict == "raise" and node.id == readiness_gate:
                raise KeyError(node.id)
            return ActionRunResult(
                node.id,
                node.command,
                verdict if node.id == readiness_gate else "pass",
                1 if node.id == readiness_gate else 0,
            )

    monkeypatch.setattr(proof_operation, "resolve_gate_policy", lambda *_a, **_k: policy)
    monkeypatch.setattr(proof_operation, "LocalGateRunner", Runner)
    calls = []
    checks, passed = proof_operation.run_plan_checks(repo=repo, plan=plan, execute=True, capacity=2)
    assert all(gate == node and root == repo for gate, node, root in calls)
    assert passed is False
    assert readiness_gate in executed
    assert not {"unit-architecture", "build", "local-install-smoke"}.intersection(executed)
    assert len(checks) == len(nodes)
    tests = next(check for check in checks if check["action_id"] == "unit-architecture")
    assert tests["exit_code"] is None
    assert isinstance(tests["diagnostics"], list)
    (diagnostic,) = tests["diagnostics"]
    assert diagnostic["kind"] == "gate_dependency"
    assert f"gate_dependency_not_proven:{readiness_gate}" in diagnostic["required_gaps"]
    assert registry["generated-artifacts"].providers == registry["repository-audit"].providers[1:]
    assert registry["generated-artifacts"].depends_on == (postexecution_dependency,)


def test_settled_gates_are_neither_run_nor_reported(tmp_path: Path) -> None:
    """A graph given a settled result keeps it, schedules only the rest and keeps plan order."""
    repo = init_git_repo(tmp_path / "repo")
    nodes, registry = _graph({"a": (), "b": ("a",)}, execution_mode="subprocess")
    settled = {"a": ActionRunResult("a", ("a",), "pass", 0)}
    ran: list[str] = []
    scheduled: list[str] = []

    class Runner(gate_runner.LocalGateRunner):
        def run(self, node, _gate, **_context):
            ran.append(node.id)
            return ActionRunResult(node.id, node.command, "pass", 0)

    results = gate_runner.run_gate_graph(
        Runner(),
        nodes,
        registry,
        root=repo,
        capacity=2,
        parallel=True,
        on_schedule=scheduled.append,
        settled=settled,
    )

    assert [result.action_id for result in results] == ["a", "b"]
    assert results[0] is settled["a"]
    assert ran == scheduled == ["b"]


@pytest.mark.parametrize("readiness", ["pass", "fail", "alone"])
def test_full_proof_waits_for_admission_only_after_readiness(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, readiness: str
) -> None:
    """Readiness runs before admission; its failure ends the proof without waiting or testing.

    A plan of readiness gates alone leaves admission nothing to protect, so it never waits.
    """
    repo = init_git_repo(tmp_path / "repo")
    nodes, registry = _graph({"lint": (), "tests": ()}, trust_bearing=True)
    for name in ("lint", "tests") if readiness == "alone" else ("lint",):
        registry[name] = registry[name].model_copy(update={"kind": "check"})
    plan = _proof_plan(repo, nodes)
    order: list[str] = []

    class Runner:
        def run(self, node, _gate, **_context):
            order.append(node.id)
            verdict = "fail" if readiness == "fail" and node.id == "lint" else "pass"
            return ActionRunResult(node.id, node.command, verdict, 0 if verdict == "pass" else 1)

    @contextmanager
    def admission():
        order.append("admission")
        yield

    monkeypatch.setattr(
        proof_operation, "resolve_gate_policy", lambda *_a, **_k: SimpleNamespace(registry=registry)
    )
    monkeypatch.setattr(proof_operation, "LocalGateRunner", Runner)
    checks, passed = proof_operation.run_plan_checks(
        repo=repo, plan=plan, execute=True, capacity=2, admission=admission
    )

    assert [check["action_id"] for check in checks] == ["lint", "tests"]
    assert passed is (readiness != "fail")
    expected = {
        "pass": ["lint", "admission", "tests"],
        "fail": ["lint"],
        "alone": ["lint", "tests"],
    }
    # The two readiness gates of a plan without others run concurrently, in either order.
    assert (sorted(order) if readiness == "alone" else order) == expected[readiness]
    if readiness == "fail":
        (diagnostic,) = checks[1]["diagnostics"]
        assert diagnostic["required_gaps"] == ["gate_dependency_not_proven:lint"]


def test_an_interrupt_that_reaches_a_gate_thread_ends_the_run_within_a_bound(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A signal the kernel hands to a gate thread must not wait for that gate to finish."""
    repo = init_git_repo(tmp_path / "repo")
    nodes, registry = _graph(
        {"lint": (), "tests": ()}, execution_mode="subprocess", trust_bearing=True
    )
    plan = _proof_plan(repo, nodes)
    gate_seconds = 3.0
    workers: list[int] = []

    class Runner:
        def run(self, node, _gate, **_context):
            # The thread that runs this gate is the one an external interrupt may reach.
            workers.append(threading.get_ident())
            # A gate waits in a native call that retries on interruption, as a subprocess wait does.
            time.sleep(gate_seconds)
            return ActionRunResult(node.id, node.command, "pass", 0, supplier="declared")

    monkeypatch.setattr(
        proof_operation, "resolve_gate_policy", lambda *_a, **_k: SimpleNamespace(registry=registry)
    )
    monkeypatch.setattr(proof_operation, "LocalGateRunner", Runner)

    # The handler runs when the caller's own thread takes the signal, before any cleanup joins
    # workers that do not answer a cancellation; the exception alone would report the join.
    sent: list[float] = []
    handled: list[float] = []

    def record(_signum: int, _frame: object) -> None:
        handled.append(monotonic() - sent[0])
        raise KeyboardInterrupt

    previous = signal.signal(signal.SIGINT, record)

    def interrupt() -> None:
        # Starting two gate threads takes over a second on a loaded host; this bound ends a hang.
        deadline = monotonic() + 30
        # Both gates must be running and the caller must be waiting on them before the signal.
        while monotonic() < deadline and len(workers) < 2:
            pass
        if len(workers) < 2:
            return
        time.sleep(0.8)
        sent.append(monotonic())
        signal.pthread_kill(workers[0], signal.SIGINT)

    helper = threading.Thread(target=interrupt, name="interrupt")
    helper.start()
    try:
        proof_operation.run_plan_checks(repo=repo, plan=plan, execute=True, capacity=2)
    except KeyboardInterrupt:
        pass
    finally:
        helper.join(timeout=5)
        signal.signal(signal.SIGINT, previous)

    assert handled, "the caller did not take the interrupt"
    assert handled[0] < 1.5, f"the caller took the interrupt after {handled[0]:.2f} s"


def test_a_run_that_is_no_longer_wanted_ends_its_running_gate(tmp_path: Path) -> None:
    """The loop asks while a gate runs, and a refusal ends that gate's own process."""
    repo = init_git_repo(tmp_path / "repo")
    nodes, registry = _graph({"tests": ()}, execution_mode="subprocess", trust_bearing=True)
    started = threading.Event()

    class Runner:
        def run(self, node, _gate, **_context):
            started.set()
            run_command(repo, ("sleep", "30"))
            return ActionRunResult(node.id, node.command, "pass", 0, supplier="declared")

    def refuse_once_started() -> None:
        if started.is_set():
            message = "candidate_base_stale"
            raise ValueError(message)

    before = monotonic()
    with pytest.raises(ValueError, match=r"^candidate_base_stale$"):
        gate_runner.run_gate_graph(
            Runner(),
            nodes,
            registry,
            root=repo,
            capacity=1,
            parallel=True,
            on_wait=refuse_once_started,
        )
    assert monotonic() - before < 15


def test_a_refused_run_still_reports_the_gate_that_finished_before(tmp_path: Path) -> None:
    """A gate that ends before the first question is reported before the refusal."""
    repo = init_git_repo(tmp_path / "repo")
    nodes, registry = _graph(
        {"lint": (), "tests": ()}, execution_mode="subprocess", trust_bearing=True
    )
    finished = threading.Event()
    reported: list[str] = []

    class Runner:
        def run(self, node, _gate, **_context):
            if node.id == "tests":
                run_command(repo, ("sleep", "30"))
            finished.set()
            return ActionRunResult(node.id, node.command, "pass", 0, supplier="declared")

    def refuse_once_finished() -> None:
        if finished.is_set():
            message = "candidate_base_stale"
            raise ValueError(message)

    with pytest.raises(ValueError, match=r"^candidate_base_stale$"):
        gate_runner.run_gate_graph(
            Runner(),
            nodes,
            registry,
            root=repo,
            capacity=2,
            parallel=True,
            on_result=lambda result: reported.append(result.action_id),
            on_wait=refuse_once_finished,
        )
    assert reported == ["lint"]


def test_a_full_proof_stops_when_another_lane_lands(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The gates after admission end once the candidate moves past the lane's head."""
    repo = init_git_repo(tmp_path / "repo")
    head = git(repo, "rev-parse", "HEAD")
    git(repo, "switch", "--quiet", "-c", "candidate/dev")
    commit_fixture_file(repo, "landed.txt", "landed\n", "chore: land another lane")
    landed = git(repo, "rev-parse", "HEAD")
    git(repo, "switch", "--quiet", "-c", "work/lane", head)
    git(repo, "update-ref", "refs/heads/candidate/dev", head)
    nodes, registry = _graph({"tests": ()}, execution_mode="subprocess", trust_bearing=True)
    plan = _proof_plan(repo, nodes)

    class Runner:
        def run(self, node, _gate, **_context):
            git(repo, "update-ref", "refs/heads/candidate/dev", landed)
            run_command(repo, ("sleep", "30"))
            return ActionRunResult(node.id, node.command, "pass", 0, supplier="declared")

    monkeypatch.setattr(
        proof_operation, "resolve_gate_policy", lambda *_a, **_k: SimpleNamespace(registry=registry)
    )
    monkeypatch.setattr(proof_operation, "LocalGateRunner", Runner)
    monkeypatch.setattr(proof_slot, "_POLL_SECONDS", 0.0)
    before = monotonic()
    with pytest.raises(ValueError, match=r"^candidate_base_stale$"):
        proof_operation.run_plan_checks(
            repo=repo, plan=plan, execute=True, capacity=1, admission=nullcontext
        )
    assert monotonic() - before < 15
