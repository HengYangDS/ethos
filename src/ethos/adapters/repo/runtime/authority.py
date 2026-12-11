"""Select the canonical package build identity for one repository runtime."""

import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

from ethos.adapters.repo.git import current_tree
from ethos.adapters.repo.git import git_common_dir
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.git import run_git
from ethos.adapters.repo.invocation_facts import invocation_fact
from ethos.adapters.repo.runtime.selection import require_installed_runtime
from ethos.adapters.repo.runtime.selection import require_runtime_selection_scope
from ethos.adapters.repo.runtime.source import source_build_identity
from ethos.adapters.repo.worktree_list import listed_worktrees
from ethos.contracts.branch.roles import load_branch_role_policy
from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.profile import load_repository_profile
from ethos.repository.release.identity import BuildIdentity
from ethos.repository.release.identity import build_identity
from ethos.repository.release.identity import packaged_build_identity
from ethos.repository.release.identity import product_version_from_text


class RuntimeBuild(NamedTuple):
    """One build observation and whether it includes the invoking source overlay."""

    identity: BuildIdentity
    source: Path | None
    invoking: bool = False


def runtime_build_identity(source: Path, *, include_overlay: bool = True) -> BuildIdentity:
    """Resolve one checkout or installed package to its canonical build identity."""
    if (source / _version_file()).is_file():
        return source_build_identity(source, include_overlay=include_overlay)
    return packaged_build_identity()


def _invoking_build(*, include_overlay: bool) -> BuildIdentity:
    """Observe the executing product's build once per invocation; its code is already running."""
    source = Path(__file__).resolve().parents[5]
    return invocation_fact(
        ("invoking-build", include_overlay),
        lambda: runtime_build_identity(source, include_overlay=include_overlay),
    )


def invoking_build_identity() -> BuildIdentity:
    """Resolve the invoking source checkout or installed package identity."""
    return _invoking_build(include_overlay=True)


def committed_build_identity() -> BuildIdentity:
    """Resolve the committed build the running code comes from, without its dirty overlay."""
    return _invoking_build(include_overlay=False)


def answering_source_commit() -> str:
    """Read the commit this build answers with, or nothing when its identity is unreadable."""
    try:
        return invoking_build_identity().source_commit
    except OSError, RuntimeError, ValueError, subprocess.SubprocessError:
        return ""


def execution_source_naming(required_commit: str, running_commit: str) -> dict[str, str]:
    """Name the commit a plan requires, the one this build answers with, and the interpreter."""
    return {
        "required_source_commit": required_commit,
        "running_source_commit": running_commit,
        "interpreter": sys.executable,
        "next_action": (
            f"{sys.executable} -I -m ethos.cli prove --execute --full --json"
            f" (plan requires {required_commit or 'an unread head'},"
            f" this build answers {running_commit or 'an unknown commit'})"
        ),
    }


def expected_runtime_build(root: Path, *, installed_runtime: Path | None = None) -> RuntimeBuild:
    """Keep accepted self-hosted authority distinct from explicit adopter supply."""
    package_source = Path(__file__).resolve().parents[5]
    source_authority = (
        package_source
        if (package_source / "pyproject.toml").is_file()
        and (package_source / _version_file()).is_file()
        else None
    )
    try:
        repo = repository_root(root)
        profile = load_repository_profile(repo).declaration
    except OSError, RuntimeError, ValueError, subprocess.CalledProcessError:
        return RuntimeBuild(_invoking_build(include_overlay=True), source_authority, invoking=True)
    if profile is None or profile.profile_id != "ethos":
        if installed_runtime is not None:
            selected = require_installed_runtime(installed_runtime)
            require_runtime_selection_scope(Path(git_common_dir(repo)), selected)
            return RuntimeBuild(selected.build, None, invoking=True)
        return RuntimeBuild(_invoking_build(include_overlay=True), source_authority, invoking=True)
    policy = load_branch_role_policy(repo)
    commit = ref_head(repo, policy.accepted_branch)
    tree = current_tree(repo, commit)
    if accepted_version_migration_pending(repo, accepted_commit=commit):
        return RuntimeBuild(_invoking_build(include_overlay=False), source_authority)
    version = run_git(repo, "show", f"{commit}:{_version_file()}", text=False).stdout.decode(
        "ascii"
    )
    identity = build_identity(
        product=product_version_from_text(version), source_commit=commit, source_tree=tree
    )
    return RuntimeBuild(identity, _accepted_worktree(repo, policy.accepted_branch))


def expected_runtime_source(root: Path) -> tuple[str, str]:
    """Return the exact source coordinates of the accepted runtime authority."""
    identity = expected_runtime_build(root).identity
    return identity.source_commit, identity.source_tree


def accepted_version_migration_pending(
    root: Path,
    *,
    accepted_commit: str | None = None,
) -> bool:
    """Return whether the accepted source predates the tracked VERSION authority."""
    repo = repository_root(root)
    commit = accepted_commit or ref_head(repo, load_branch_role_policy(repo).accepted_branch)
    return (
        run_git(repo, "cat-file", "-e", f"{commit}:{_version_file()}", check=False).returncode != 0
    )


def _version_file() -> str:
    """Name the tracked version source as the paradigm declares it."""
    return load_repository_paradigm().release.version_file


def _accepted_worktree(repo: Path, branch: str) -> Path:
    expected_ref = f"refs/heads/{branch}"
    records = listed_worktrees(repo) or ()
    return next(
        (Path(record["worktree"]) for record in records if record.get("branch") == expected_ref),
        repo,
    ).resolve()
