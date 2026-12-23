"""Dependency-ready execution with bounded readers and exclusive writers."""

import json
import os
import shutil
import subprocess
from concurrent.futures import FIRST_COMPLETED
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import wait
from contextlib import ExitStack
from contextvars import copy_context
from dataclasses import asdict
from dataclasses import dataclass
from dataclasses import replace
from functools import cache
from functools import partial
from graphlib import TopologicalSorter
from pathlib import Path
from threading import Lock
from time import monotonic
from typing import TYPE_CHECKING
from typing import Any

from ethos.adapters.gates.child_environment import command_origin
from ethos.adapters.gates.child_environment import locked_toolchain
from ethos.adapters.gates.child_environment import names_a_path
from ethos.adapters.gates.input_key import watching
from ethos.adapters.gates.javascript.execution import prepare_command
from ethos.adapters.gates.javascript.execution import retain_attempt
from ethos.adapters.gates.native.attempt import gate_attempt
from ethos.adapters.gates.native.attempt import gate_execution
from ethos.adapters.gates.scratch import attempt_root
from ethos.adapters.gates.scratch import bind_scratch
from ethos.adapters.gates.verification import assert_provider_execution_source
from ethos.adapters.gates.verification import classify_action_result
from ethos.adapters.gates.verification import failure_evidence
from ethos.adapters.gates.verification import failure_part
from ethos.adapters.gates.verification import provider_reports
from ethos.adapters.process import ProcessExecutionError
from ethos.adapters.process import command_outcome
from ethos.adapters.process import command_scope
from ethos.adapters.process import stream_text
from ethos.adapters.repo.dependency_acceptance import captured_dependency_acceptance
from ethos.adapters.repo.dependency_acceptance import decision_gaps
from ethos.adapters.repo.git import current_tracked_head
from ethos.contracts.gate_providers import provider_spellings
from ethos.contracts.plan import TransitionPlan
from ethos.contracts.verdict import Verdict
from ethos.contracts.verdict import execution_succeeded
from ethos.contracts.verdict import reduce_verdicts
from ethos.repository.paradigm.parameters import parameter_source
from ethos.repository.paradigm.parameters import seconds
from ethos.repository.policy.gates import gate_execution_identity
from ethos.repository.policy.quality.dependency_acceptance import native_dependency_audit_scope

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Mapping

    from ethos.contracts.gates import Gate
    from ethos.contracts.plan import PlanNode


# The main thread wakes this often while gates run. A process-directed interrupt may reach a
# gate thread, and the handler runs only once the main thread returns to the interpreter, so an
# unbounded wait would hold the caller's cancellation until a gate finishes.
_INTERRUPT_POLL_SECONDS = 0.25


@dataclass(frozen=True, slots=True)
class ActionRunResult:
    action_id: str
    command: tuple[str, ...]
    verdict: Verdict
    exit_code: int | None
    stdout: str = ""
    stderr: str = ""
    diagnostics: tuple[dict[str, Any], ...] = ()
    verification: dict[str, object] | None = None
    started_after_seconds: float | None = None
    duration_seconds: float | None = None
    timeout_seconds: int | None = None
    timeout_source: str | None = None
    # What a declared command started and its supplier; a provider gate names neither.
    executable: str = ""
    supplier: str = ""


class DryRunRunner:
    def run(self, node: PlanNode, _gate: Gate, *, root: Path) -> ActionRunResult:
        root.resolve(strict=True)
        return ActionRunResult(
            action_id=node.id,
            command=node.command,
            verdict="unknown",
            exit_code=None,
        )


class LocalGateRunner:
    """Execute a declared provider directly or an external adapter command."""

    def __init__(self, *, candidate: bool = False) -> None:
        self.candidate = candidate
        # One runner reads a repository's lock once, however many commands start together.
        self.locked, self.reading = cache(locked_toolchain), Lock()

    def _supply(self, word: str, root: Path) -> dict[str, list[dict[str, object]]]:
        """Read a repository's lock once a runner, and never for a first word that is a path."""
        if names_a_path(word):
            return {}
        with self.reading:
            return self.locked(root)[2]

    def run(self, node: PlanNode, gate: Gate, *, root: Path) -> ActionRunResult:
        result = None
        try:
            with ExitStack() as attempt_scope:
                result = self._run(node, gate, root=root, attempt_scope=attempt_scope)
        except ProcessExecutionError as error:
            if error.reason != "native_attempt_source_binding":
                raise
            failed = result or ActionRunResult(node.id, node.command, "block", None)
            return replace(
                failed,
                verdict="block",
                diagnostics=(
                    *failed.diagnostics,
                    {
                        "kind": "native_source_binding",
                        **error.evidence(),
                        "required_gaps": [error.code],
                    },
                ),
            )
        else:
            return result

    def _run(
        self, node: PlanNode, gate: Gate, *, root: Path, attempt_scope: ExitStack
    ) -> ActionRunResult:
        if node.command != gate_execution_identity(gate):
            return ActionRunResult(
                action_id=node.id,
                command=node.command,
                verdict="block",
                exit_code=1,
                diagnostics=(
                    {
                        "kind": "gate_execution_identity",
                        "required_gaps": [f"gate_execution_identity_mismatch:{node.id}"],
                    },
                ),
            )
        if gate.providers:
            return _run_providers(node, gate, root, self, candidate=self.candidate)
        command, scratch = bind_scratch(self, gate.command)
        invoked = Path(command[0])
        executable = (
            str(invoked if invoked.is_absolute() else root / invoked)
            if invoked.is_absolute()
            or any(separator and separator in command[0] for separator in (os.sep, os.altsep))
            else shutil.which(command[0])
        )
        execution_command = (
            (str(Path(executable).absolute()), *command[1:]) if executable else command
        )
        # The lock is read before the deadline starts: a slow read takes no time from a command.
        origin = command_origin(command[0], executable, self._supply(command[0], root))
        deadline = monotonic() + gate_timeout(gate)[0]
        native_evidence = None
        node_attempt = None
        if set(provider_spellings("provider.code-behavior")).intersection(
            gate.verification_providers
        ) and (
            preparation := prepare_command(
                root, execution_command, attempt_root=partial(attempt_root, self)
            )
        ):
            node_attempt = attempt_scope.enter_context(preparation)
        try:
            completed, native_evidence = gate_attempt(
                root,
                gate,
                execution_command,
                timeout=max(0, deadline - monotonic()),
                env=node_attempt.environment() if node_attempt is not None else None,
                remove_env=("NODE_OPTIONS", "NODE_PATH", "NODE_V8_COVERAGE")
                if node_attempt is not None
                else (),
                scratch=scratch,
                # A maker resolves it where it opens its directory, so a run that starts none
                # makes none.
                attempt_root=partial(attempt_root, self),
            )
        except subprocess.TimeoutExpired as exc:
            stdout, stderr = stream_text(exc.stdout), stream_text(exc.stderr)
            observation: dict[str, object] = {}
            if node_attempt is not None:
                observed = {
                    "language": "javascript",
                    "source_tree": node_attempt.source_tree,
                    "raw_directory": str(node_attempt.output / "raw"),
                    "argv": execution_command,
                    "timeout": exc.timeout,
                    "stdout": stdout,
                    "stderr": stderr,
                    "verdict": "unknown",
                    "required_gaps": [f"gate_timeout:{node.id}"],
                }
                observation = {
                    "observation": {"artifact": retain_attempt(root, node_attempt.output, observed)}
                }
            return ActionRunResult(
                action_id=node.id,
                command=node.command,
                verdict="unknown",
                exit_code=124,
                stdout=stdout,
                stderr=stderr,
                **origin,
                diagnostics=(
                    {
                        "kind": "gate_timeout",
                        "timeout_seconds": exc.timeout,
                        "required_gaps": [f"gate_timeout:{node.id}"],
                        **observation,
                    },
                ),
            )
        except ProcessExecutionError as exc:
            if not isinstance(exc.__cause__, FileNotFoundError):
                raise
            missing = str(exc.__cause__.filename or command[0])
            # A gate whose command is absent observed nothing, so its facts are unknown.
            return ActionRunResult(
                action_id=node.id,
                command=node.command,
                verdict="unknown",
                exit_code=127,
                stderr=str(exc.__cause__),
                **origin,
                diagnostics=(
                    {
                        "kind": "command_not_found",
                        "missing": missing,
                        "cwd": str(root),
                        "required_gaps": [f"missing_command:{missing}"],
                    },
                ),
            )
        timeout_gap = (
            f"gate_timeout:{node.id}"
            if native_evidence is not None and "native_execution_timeout" in native_evidence.gaps
            else None
        )
        if (
            scope := native_dependency_audit_scope(gate.model_dump(mode="python"))
        ) and timeout_gap is None:
            decision = captured_dependency_acceptance(
                completed.stdout,
                head=current_tracked_head(root),
                source=lambda name: (root / name).read_bytes(),
                scope=scope,
            )
            verdict = "block" if completed.returncode != 0 else decision["verdict"]
            diagnostics = (
                {
                    "kind": "dependency_acceptance",
                    "verdict": verdict,
                    "required_gaps": [] if verdict == "pass" else decision_gaps(decision),
                },
            )
        else:
            verdict, diagnostics = classify_action_result(
                exit_code=completed.returncode,
                stdout=completed.stdout,
                timeout_gap=timeout_gap,
            )
        execution = ActionRunResult(
            action_id=node.id,
            command=node.command,
            verdict=verdict,
            exit_code=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            diagnostics=diagnostics,
            **origin,
        )
        native = gate_execution(
            root,
            node.command,
            command,
            completed,
            executable=execution_command[0] if executable else "",
            evidence=native_evidence,
        )
        verification: dict[str, object] | None = (
            {
                "gate": gate.id,
                "native_artifact": native.evidence.artifact,
                "providers": [],
            }
            if native.evidence is not None
            else None
        )
        if (verdict == "pass" or node_attempt is not None) and gate.verification_providers:
            reports, verdict, provider_diagnostics = provider_reports(
                gate.id,
                gate.verification_providers,
                root,
                timeout_seconds=max(0, deadline - monotonic()),
                execution=replace(native, node_attempt=node_attempt),
                attempt_root=partial(attempt_root, self),
            )
            verdict = reduce_verdicts(execution.verdict, verdict)
            verification = {
                **(verification or {}),
                "gate": gate.id,
                "providers": reports,
            }
            diagnostics = (*diagnostics, *provider_diagnostics)
        return replace(
            execution,
            verdict=verdict,
            exit_code=completed.returncode
            if native.evidence is not None
            else (completed.returncode if verification is None else int(verdict != "pass")),
            diagnostics=diagnostics,
            verification=verification,
        )


def _tiers(
    nodes: tuple[PlanNode, ...], gates: Mapping[str, Gate]
) -> tuple[tuple[str, ...], frozenset[str]]:
    """Split a plan into its readiness tier and the test and package gates that start the rest."""
    ordered = TransitionPlan.closure(nodes)
    postexecution: set[str] = set()
    roots: set[str] = set()
    for node in ordered:
        if postexecution.intersection(node.depends_on):
            postexecution.add(node.id)
        elif gates[node.id].kind in {"test", "package"}:
            postexecution.add(node.id)
            roots.add(node.id)
    return tuple(node.id for node in ordered if node.id not in postexecution), frozenset(roots)


def readiness_tier(nodes: tuple[PlanNode, ...], gates: Mapping[str, Gate]) -> tuple[str, ...]:
    """Return the gates that are neither test nor package gates and depend on none, in order."""
    return _tiers(nodes, gates)[0]


def _scheduled_nodes(
    nodes: tuple[PlanNode, ...],
    gates: Mapping[str, Gate],
) -> tuple[PlanNode, ...]:
    """Make the test and package gates that start the rest wait for the whole readiness tier."""
    readiness, roots = _tiers(nodes, gates)
    return tuple(
        node.model_copy(update={"depends_on": tuple(dict.fromkeys((*node.depends_on, *readiness)))})
        if node.id in roots
        else node
        for node in nodes
    )


def _ready_checks(
    nodes: tuple[PlanNode, ...],
    gates: Mapping[str, Gate],
    ready: set[str],
    active: tuple[str, ...],
    capacity: int,
) -> tuple[PlanNode, ...]:
    """Choose a bounded compatible ready set without introducing a global wave."""
    selected: list[PlanNode] = []
    candidates = sorted(
        (node for node in nodes if node.id in ready),
        key=lambda node: not gates[node.id].writes_files,
    )
    occupied = list(active)
    reserved = sum(min(gates[name].cpu_reservation, capacity) for name in active)
    for node in candidates:
        if len(occupied) >= capacity:
            break
        demand = min(gates[node.id].cpu_reservation, capacity)
        if reserved + demand <= capacity and not any(
            gates[node.id].conflicts_with(gates[other]) for other in occupied
        ):
            selected.append(node)
            occupied.append(node.id)
            reserved += demand
    return tuple(selected)


def run_gate_graph(
    runner: DryRunRunner | LocalGateRunner,
    nodes: tuple[PlanNode, ...],
    gates: Mapping[str, Gate],
    *,
    root: Path,
    capacity: int,
    parallel: bool,
    on_schedule: Callable[[str], None] | None = None,
    on_result: Callable[[ActionRunResult], None] | None = None,
    on_wait: Callable[[], None] = lambda: None,
    settled: Mapping[str, ActionRunResult] | None = None,
    epoch: float | None = None,
) -> tuple[ActionRunResult, ...]:
    """Run ready nonconflicting checks once and return canonical plan order.

    A settled result stands for its gate: it is neither run nor reported again, and its
    dependents judge it like any result of this run. An `epoch` shared across runs keeps
    every gate's start offset on one timeline.
    `on_wait` is called while gates run in parallel; what it raises ends them and the run.
    """
    if capacity < 1:
        message = "proof_node_capacity_invalid"
        raise ValueError(message)
    scheduled = _scheduled_nodes(nodes, gates)
    if not isinstance(runner, DryRunRunner):
        assert_provider_execution_source(root, tuple(gates[node.id] for node in nodes))
    graph = TopologicalSorter({node.id: node.depends_on for node in scheduled})
    graph.prepare()
    ready: set[str] = set()
    known = dict(settled or {})
    results: dict[str, ActionRunResult] = {}
    running = {}
    limit = capacity if parallel else 1
    epoch = monotonic() if epoch is None else epoch
    scheduled_event = on_schedule or (lambda _action_id: None)
    completed_event = on_result or (lambda _result: None)

    run = partial(_run_ready_gate, runner, results=results, root=root, epoch=epoch)

    with ThreadPoolExecutor(max_workers=limit) as executor, command_scope():
        while graph.is_active():
            fresh = graph.get_ready()
            for node_id in (node_id for node_id in fresh if node_id in known):
                results[node_id] = known[node_id]
                graph.done(node_id)
            ready.update(node_id for node_id in fresh if node_id not in known)
            selected = _ready_checks(scheduled, gates, ready, tuple(running.values()), limit)
            for node in selected:
                ready.remove(node.id)
                scheduled_event(node.id)
                if not parallel or isinstance(runner, DryRunRunner):
                    results[node.id] = run(node, gates[node.id])
                    completed_event(results[node.id])
                    graph.done(node.id)
                else:
                    future = executor.submit(copy_context().run, run, node, gates[node.id])
                    running[future] = node.id
            if selected:
                continue
            if running:
                # Asked before the wait: the gates that the last wait returned are recorded.
                on_wait()
                completed, _pending = wait(
                    running, return_when=FIRST_COMPLETED, timeout=_INTERRUPT_POLL_SECONDS
                )
                for future in completed:
                    node_id = running.pop(future)
                    results[node_id] = future.result()
                    completed_event(results[node_id])
                    graph.done(node_id)
    return tuple(results[node.id] for node in nodes)


def _run_ready_gate(
    runner: DryRunRunner | LocalGateRunner,
    node: PlanNode,
    gate: Gate,
    *,
    results: Mapping[str, ActionRunResult],
    root: Path,
    epoch: float,
) -> ActionRunResult:
    """Execute only when every settled prerequisite carries successful evidence."""
    unmet = [key for key in node.depends_on if not execution_succeeded(asdict(results[key]))]
    if unmet and not isinstance(runner, DryRunRunner):
        # A gate that cannot run takes its unmet prerequisites' class: unknown stays unknown.
        held = ("unknown" if results[key].verdict == "unknown" else "block" for key in unmet)
        gaps = [f"gate_dependency_not_proven:{key}" for key in unmet]
        cause = ({"kind": "gate_dependency", "required_gaps": gaps},)
        return ActionRunResult(
            node.id, node.command, reduce_verdicts(*held), None, diagnostics=cause
        )
    started = monotonic()
    try:
        result = runner.run(node, gate, root=root)
        timeout, source = (None, None) if isinstance(runner, DryRunRunner) else gate_timeout(gate)
    except Exception as error:
        verdict, gaps = failure_part(
            error, class_gap=f"gate_runner_error:{node.id}", timeout_gap=f"gate_timeout:{node.id}"
        )
        process = (
            {"process_failure": error.evidence()}
            if isinstance(error, ProcessExecutionError)
            else {}
        )
        cause = {
            "kind": "gate_runner_error",
            **command_outcome(error, cwd=root),
            **process,
            **failure_evidence(error),
            "required_gaps": [*gaps],
        }
        return ActionRunResult(
            node.id,
            node.command,
            verdict,
            1,
            diagnostics=(cause,),
            started_after_seconds=started - epoch,
            duration_seconds=monotonic() - started,
        )
    if isinstance(runner, DryRunRunner):
        return result
    return replace(
        result,
        started_after_seconds=started - epoch,
        duration_seconds=monotonic() - started,
        timeout_seconds=timeout,
        timeout_source=source,
    )


def gate_timeout(gate: Gate) -> tuple[float, str]:
    """Return a gate's deadline and its source: the gate, its repository or the default."""
    return declared_timeout(gate.timeout_seconds)


def declared_timeout(declared: int | None) -> tuple[float, str]:
    """Return the deadline of a gate that declares `declared` seconds, or none, and its source."""
    return (
        (declared, "gate")
        if declared
        else (seconds("gate"), parameter_source("timeout", "gate_seconds"))
    )


def _run_providers(
    node: PlanNode, gate: Gate, root: Path, runner: LocalGateRunner, *, candidate: bool
) -> ActionRunResult:

    with watching(root, gate.id, ("provider", *gate.providers)):
        reports, verdict, diagnostics = provider_reports(
            gate.id,
            gate.providers,
            root,
            timeout_seconds=gate_timeout(gate)[0],
            candidate=candidate,
            attempt_root=partial(attempt_root, runner),
        )
    payload = {"verdict": verdict, "gate": gate.id, "providers": reports}
    return ActionRunResult(
        action_id=node.id,
        command=node.command,
        verdict=verdict,
        exit_code=0 if verdict == "pass" else 1,
        stdout=json.dumps(payload, sort_keys=True, separators=(",", ":")),
        diagnostics=diagnostics,
    )
