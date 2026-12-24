"""Judge staged index blobs through the public `pre-commit` hook."""

from io import StringIO
from typing import TYPE_CHECKING

from ethos.adapters.repo.hook.protocol import execute_hook
from tests.support.governed_repository import write_tree
from tests.support.runtime_scenarios import git_process

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def assert_staged(
    repo: Path,
    capsys: pytest.CaptureFixture[str],
    staged: dict[str, str],
    unstaged: dict[str, str],
    gap: str,
) -> None:
    """Stage some files, then change others: the staged bytes alone draw the gap, or none."""
    write_tree(repo, staged)
    assert git_process(repo, "add", *staged).returncode == 0
    write_tree(repo, unstaged)
    assert execute_hook(repo, "pre-commit", (), stdin=StringIO()) == int(bool(gap))
    error = capsys.readouterr().err
    assert (gap in error) if gap else not error
