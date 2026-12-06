"""Commit-range fixtures shared by the admission tests of this package."""

from typing import TYPE_CHECKING

import ethos.adapters.repo.commit.integration as integration
from tests.support.governed_repository import git

if TYPE_CHECKING:
    from pathlib import Path


def policy_text() -> str:
    """Return a tracked commit policy that admits only `fix:` subjects."""
    return '[commit_policy]\nsubject_pattern = "^fix: .+"\n'


def commit_named(repo: Path, subject: str, name: str, *, policy: str | None = None) -> str:
    """Commit one file named after `name`, and the tracked policy when one is given."""
    if policy is not None:
        path = repo / ".ethos/workspace.toml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(policy, encoding="utf-8")
    (repo / f"{name}.txt").write_text(f"{name}\n", encoding="utf-8")
    git(repo, "add", ".")
    git(repo, "commit", "-m", subject)
    return git(repo, "rev-parse", "HEAD")


def range_report(
    repo: Path,
    *,
    proposed: str,
    remote: str,
    target: str = "refs/heads/dev",
    remote_name: str = "origin",
    trusted_baseline: str = "",
) -> dict[str, object]:
    """Admit one proposed update of `target` against the remote head that it replaces."""
    return integration.commit_range_admission_report(
        repo,
        target_ref=target,
        proposed_head=proposed,
        remote_head=remote,
        remote_name=remote_name,
        trusted_baseline=trusted_baseline,
    )
