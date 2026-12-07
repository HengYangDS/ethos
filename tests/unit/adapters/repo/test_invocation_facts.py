"""Within one application invocation, Git reads one immutable object once."""

import sys
from contextlib import nullcontext
from types import SimpleNamespace
from typing import TYPE_CHECKING
from typing import Any

import pytest

import ethos.adapters.process as process_adapter
import ethos.adapters.repo.invocation_facts as invocation_facts
import ethos.adapters.repo.runtime.authority as authority
import ethos.application.console as console
import ethos.cli as cli
import ethos.surface.cli.application as application
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.invocation_facts import invocation_scope
from ethos.application.invocation import application_result
from ethos.result import EthosResult
from tests.support.governed_repository import commit_fixture_file
from tests.support.governed_repository import git
from tests.support.governed_repository import init_git_repo

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


@pytest.fixture
def launched(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, ...]]:
    """Record the Git arguments of every process actually started."""
    started: list[tuple[str, ...]] = []
    original = process_adapter.run_command

    def recording(root: Path, command: tuple[str, ...], **kwargs: Any) -> Any:
        started.append(tuple(command[1:]))
        return original(root, command, **kwargs)

    monkeypatch.setattr(process_adapter, "run_command", recording)
    return started


def _immutable_reads(head: str) -> tuple[tuple[str, ...], ...]:
    return (
        ("rev-parse", "--verify", "--quiet", f"{head}^{{tree}}"),
        ("show", f"{head}:README.md"),
        ("cat-file", "-p", head),
        ("ls-tree", "-r", "-z", head),
        ("merge-base", "--is-ancestor", head, head),
    )


def test_an_invocation_reads_each_immutable_object_once(
    tmp_path: Path, launched: list[tuple[str, ...]]
) -> None:
    """Repeated reads named only by full object IDs reuse the first successful result."""
    repo = init_git_repo(tmp_path / "repo")
    head = git(repo, "rev-parse", "HEAD")

    with invocation_scope():
        first = [run_git(repo, *argv).stdout for argv in _immutable_reads(head)]
        again = [run_git(repo, *argv).stdout for argv in _immutable_reads(head)]
    after = run_git(repo, *_immutable_reads(head)[0]).stdout

    assert again == first
    assert after == first[0]
    assert launched == [*_immutable_reads(head), _immutable_reads(head)[0]]


@pytest.mark.parametrize(
    "argv",
    [
        lambda head: ("rev-parse", head[:12]),
        lambda head: ("show", head),
        lambda _head: ("show",),
        lambda head: ("cat-file", "--textconv", f"{head}:README.md"),
        lambda _head: ("rev-list", "--all"),
        lambda head: ("merge-base", "--fork-point", head),
        lambda head: ("-c", "core.quotePath=false", "rev-parse", head),
        lambda _head: ("status", "--porcelain"),
    ],
    ids=[
        "abbreviated",
        "show-object",
        "show-head",
        "textconv",
        "rev-list-all",
        "fork-point",
        "configured",
        "status",
    ],
)
def test_mutable_or_interpreted_reads_are_observed_every_time(
    tmp_path: Path, launched: list[tuple[str, ...]], argv: Callable[[str], tuple[str, ...]]
) -> None:
    """Refs, abbreviations, worktree state and configuration-dependent output stay fresh."""
    repo = init_git_repo(tmp_path / "repo")
    head = git(repo, "rev-parse", "HEAD")

    with invocation_scope():
        run_git(repo, *argv(head), check=False)
        run_git(repo, *argv(head), check=False)

    assert launched == [argv(head), argv(head)]


def test_overridden_input_or_environment_is_observed_every_time(
    tmp_path: Path, launched: list[tuple[str, ...]]
) -> None:
    """A caller's stdin, environment or spooled output is never answered from reuse."""
    repo = init_git_repo(tmp_path / "repo")
    head = git(repo, "rev-parse", "HEAD")
    tree = ("rev-parse", f"{head}^{{tree}}")

    with invocation_scope():
        for _ in range(2):
            run_git(repo, *tree, env={"GIT_NOTES_REF": "refs/notes/other"})
            run_git(repo, *tree, stdin="")
            run_git(repo, *tree, spool_stdout=True, text=False)

    assert launched == [tree] * 6


def test_a_failed_read_is_observed_again_until_it_succeeds(
    tmp_path: Path, launched: list[tuple[str, ...]]
) -> None:
    """An object that is absent now may arrive later, so only success is reused."""
    repo = init_git_repo(tmp_path / "repo")
    (repo / "arrived.txt").write_text("arrived\n", encoding="utf-8")
    blob = git(repo, "hash-object", "arrived.txt")
    exists = ("cat-file", "-e", blob)

    with invocation_scope():
        missing = run_git(repo, *exists, check=False).returncode
        commit_fixture_file(repo, "arrived.txt", "arrived\n", "chore: add the object")
        present = run_git(repo, *exists, check=False).returncode
        reused = run_git(repo, *exists, check=False).returncode

    assert (missing != 0, present, reused) == (True, 0, 0)
    assert launched.count(exists) == 2


def test_a_reader_cannot_alter_a_reused_result(
    tmp_path: Path, launched: list[tuple[str, ...]]
) -> None:
    """Each reader receives its own result object."""
    repo = init_git_repo(tmp_path / "repo")
    head = git(repo, "rev-parse", "HEAD")
    tree = ("rev-parse", f"{head}^{{tree}}")

    with invocation_scope():
        first = run_git(repo, *tree)
        expected = first.stdout
        first.stdout = "altered"
        second = run_git(repo, *tree)
        second.stdout = "altered again"
        third = run_git(repo, *tree)

    assert (second.stdout, third.stdout) == ("altered again", expected)
    assert len(launched) == 1


def test_nested_scopes_share_one_invocation_and_its_budget(
    tmp_path: Path, launched: list[tuple[str, ...]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """An inner scope keeps the outer reuse, and output beyond the budget is not retained."""
    repo = init_git_repo(tmp_path / "repo")
    head = git(repo, "rev-parse", "HEAD")
    tree = ("rev-parse", f"{head}^{{tree}}")
    show = ("show", f"{head}:README.md")
    monkeypatch.setattr(invocation_facts, "IMMUTABLE_READ_BYTES", len(f"{head}\n"))

    with invocation_scope():
        run_git(repo, *tree)
        with invocation_scope():
            run_git(repo, *tree)
            run_git(repo, *show)
        run_git(repo, *tree)
        run_git(repo, *show)

    assert launched == [tree, show, show]


def test_an_application_operation_reuses_its_immutable_reads(
    tmp_path: Path, launched: list[tuple[str, ...]]
) -> None:
    """Every operation behind the shared application boundary is one reuse invocation."""
    repo = init_git_repo(tmp_path / "repo")
    head = git(repo, "rev-parse", "HEAD")
    tree = ("rev-parse", f"{head}^{{tree}}")

    @application_result("probe")
    def operation(root: Path) -> EthosResult:
        run_git(root, *tree)
        run_git(root, *tree)
        return EthosResult(command="probe", verdict="pass", state="observed")

    operation(repo)
    operation(repo)

    assert launched == [tree, tree]


def test_an_invocation_observes_the_running_build_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """The executing product's build is one fact per invocation and fresh across invocations."""
    observed: list[bool] = []

    def observe(_source: Path, *, include_overlay: bool = True) -> object:
        observed.append(include_overlay)
        return SimpleNamespace(source_commit=f"{len(observed):040x}")

    monkeypatch.setattr(authority, "source_build_identity", observe)
    with invocation_scope():
        first = authority.invoking_build_identity()
        second = authority.invoking_build_identity()
    later = authority.invoking_build_identity()

    assert first is second
    assert first != later
    assert observed == [True, True]


@pytest.mark.parametrize(
    ("command", "observations"), [(["prove", "--json"], 1), (["mcp", "serve"], 2)]
)
def test_each_command_but_the_mcp_server_is_one_invocation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, command: list[str], observations: int
) -> None:
    """A command observes an invocation fact once; the long-running MCP server observes it again."""
    observed: list[int] = []

    def dispatch(_arguments: object) -> None:
        for _ in range(2):
            invocation_facts.invocation_fact(("cli-entry",), lambda: observed.append(1))

    monkeypatch.setattr(console, "command_scope", lambda **_: nullcontext())
    monkeypatch.setattr(application, "run_application", dispatch)
    monkeypatch.setattr(sys, "argv", ["ethos", *command, "--root", str(tmp_path)])

    cli.main()

    assert len(observed) == observations


@pytest.mark.parametrize(
    "argv",
    [
        ("rev-parse", "HEAD"),
        ("rev-parse", "--verify", "HEAD"),
        ("branch", "--show-current"),
        ("worktree", "list", "--porcelain", "-z"),
        ("for-each-ref", "--format=%(refname)%00%(objectname)", "refs/ethos/attestations-set"),
    ],
    ids=["head", "verified-ref", "branch", "worktrees", "attestation-refs"],
)
def test_declared_repository_reads_share_within_one_invocation(
    tmp_path: Path, launched: list[tuple[str, ...]], argv: tuple[str, ...]
) -> None:
    """A declared repository read is observed once per invocation until an effect runs."""
    repo = init_git_repo(tmp_path / "repo")

    with invocation_scope():
        first = run_git(repo, *argv).stdout
        again = run_git(repo, *argv).stdout

    assert again == first
    assert launched == [argv]


def test_an_undeclared_command_ends_the_sharing(
    tmp_path: Path, launched: list[tuple[str, ...]]
) -> None:
    """Any command that may change the repository makes earlier repository reads stale."""
    repo = init_git_repo(tmp_path / "repo")

    with invocation_scope():
        run_git(repo, "rev-parse", "HEAD")
        run_git(repo, "update-ref", "refs/heads/elsewhere", "HEAD")
        run_git(repo, "rev-parse", "HEAD")

    head = ("rev-parse", "HEAD")
    assert launched == [head, ("update-ref", "refs/heads/elsewhere", "HEAD"), head]


def test_an_effect_with_its_own_environment_ends_the_sharing(
    tmp_path: Path, launched: list[tuple[str, ...]]
) -> None:
    """A command given its own environment is never shared, but an effect still ends the sharing.

    The Git ref transaction runs `update-ref` with its own environment; the observations made
    before it must not survive it.
    """
    repo = init_git_repo(tmp_path / "repo")
    environment = {
        "GIT_AUTHOR_NAME": "Sharing Test",
        "GIT_AUTHOR_EMAIL": "sharing@example.com",
        "GIT_COMMITTER_NAME": "Sharing Test",
        "GIT_COMMITTER_EMAIL": "sharing@example.com",
    }

    with invocation_scope():
        before = run_git(repo, "rev-parse", "HEAD").stdout.strip()
        run_git(repo, "commit", "--allow-empty", "--message", "second", env=environment)
        after = run_git(repo, "rev-parse", "HEAD").stdout.strip()

    assert before != after
    head = ("rev-parse", "HEAD")
    assert launched == [head, ("commit", "--allow-empty", "--message", "second"), head]


def test_a_symbolic_ref_write_is_not_an_observation() -> None:
    """A symbolic-ref query names exactly one ref; a target or a delete changes it."""
    assert invocation_facts.read_kind(("symbolic-ref", "HEAD")) == "read"
    assert invocation_facts.read_kind(("symbolic-ref", "--short", "HEAD")) == "read"
    assert invocation_facts.read_kind(("symbolic-ref", "refs/heads/one", "refs/heads/two")) is None
    assert invocation_facts.read_kind(("symbolic-ref", "--delete", "refs/heads/one")) is None


def test_an_uncached_observation_keeps_the_sharing(
    tmp_path: Path, launched: list[tuple[str, ...]]
) -> None:
    """A read that is not shareable still is an observation: it does not end the sharing."""
    repo = init_git_repo(tmp_path / "repo")

    with invocation_scope():
        run_git(repo, "rev-parse", "HEAD")
        run_git(repo, "status", "--porcelain")
        run_git(repo, "rev-parse", "HEAD")

    assert launched == [("rev-parse", "HEAD"), ("status", "--porcelain")]


def test_a_read_after_an_effect_observes_it(
    tmp_path: Path, launched: list[tuple[str, ...]]
) -> None:
    """A commit made through the adapter ends the sharing and the next read sees it."""
    repo = init_git_repo(tmp_path / "repo")

    with invocation_scope():
        before = run_git(repo, "rev-parse", "HEAD").stdout.strip()
        run_git(
            repo,
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.invalid",
            "commit",
            "--allow-empty",
            "--quiet",
            "-m",
            "move",
        )
        after = run_git(repo, "rev-parse", "HEAD").stdout.strip()

    assert after != before
    assert launched.count(("rev-parse", "HEAD")) == 2


def test_the_switch_restores_per_call_execution(
    tmp_path: Path, launched: list[tuple[str, ...]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The diagnostic switch turns the sharing off so one tree gives both readings."""
    monkeypatch.setenv("ETHOS_GIT_SHARE_READS", "0")
    repo = init_git_repo(tmp_path / "repo")

    with invocation_scope():
        run_git(repo, "rev-parse", "HEAD")
        run_git(repo, "rev-parse", "HEAD")

    assert launched.count(("rev-parse", "HEAD")) == 2


def test_the_common_dir_is_observed_once_per_invocation(
    tmp_path: Path, launched: list[tuple[str, ...]]
) -> None:
    """The common dir is fixed for a repository, so one invocation asks Git once."""
    repo = init_git_repo(tmp_path / "repo")

    with invocation_scope():
        values = [git_common_dir(repo) for _ in range(10)]

    assert values[0].endswith(".git")
    assert set(values) == {values[0]}
    assert launched.count(("rev-parse", "--git-common-dir")) == 1
