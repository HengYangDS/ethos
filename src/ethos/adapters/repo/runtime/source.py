"""Build-isolation-safe observation of one source build identity.

Every third-party module that this module loads, directly or through its imports, is declared in
`[build-system] requires` or provided by that declaration's closure;
`tests/architecture/test_build_requirements.py` refuses a build hook that breaks it.
"""

import tempfile
from pathlib import Path
from time import monotonic

from ethos.adapters.repo.git import GitExecutionError
from ethos.adapters.repo.git import run_git
from ethos.contracts.digest import is_object_id
from ethos.repository.paradigm.parameters import seconds
from ethos.repository.release.identity import BuildIdentity
from ethos.repository.release.identity import build_identity
from ethos.repository.release.identity import load_build_identity_bytes
from ethos.repository.release.identity import product_version
from ethos.repository.release.resources import BUILD_IDENTITY_RESOURCE
from ethos.repository.release.resources import SDIST_RESOURCE_ROOT

_SOURCE_BUILD_IDENTITY = SDIST_RESOURCE_ROOT / BUILD_IDENTITY_RESOURCE


def source_build_identity(root: Path, *, include_overlay: bool = True) -> BuildIdentity:
    """Compile the current Git checkout into its exact build identity."""
    commit, tree = source_git_identity(root, include_overlay=include_overlay)
    return build_identity(
        product=product_version(root),
        source_commit=commit,
        source_tree=tree,
    )


def build_input_identity(root: Path) -> BuildIdentity:
    """Resolve a Git checkout or its carried sdist build identity."""
    if (root / ".git").exists():
        return source_build_identity(root)
    try:
        return load_build_identity_bytes((root / _SOURCE_BUILD_IDENTITY).read_bytes())
    except OSError as error:
        message = "package_build_identity_missing"
        raise ValueError(message) from error


def source_distribution_version() -> str:
    """Hatch dynamic-version source for the current checkout."""
    return build_input_identity(Path(__file__).resolve().parents[5]).distribution_version


def source_git_identity(root: Path, *, include_overlay: bool = True) -> tuple[str, str]:
    """Return exact HEAD and the effective non-ignored source-build overlay."""
    deadline = monotonic() + seconds("git")
    commit, committed = _source_coordinates(root, "HEAD", deadline=deadline)
    tree = committed
    if include_overlay:
        clean = not _git(
            root,
            "status",
            "--porcelain=v1",
            "--untracked-files=all",
            "--ignored=no",
            deadline=deadline,
        )
        flags = _git(root, "ls-files", "-v", "-z", deadline=deadline) if clean else ""
        ordinary = all(record.startswith("H ") for record in flags.split("\0") if record)
        tree = ""
        if clean and ordinary:
            still_clean = not _git(
                root,
                "status",
                "--porcelain=v1",
                "--untracked-files=all",
                "--ignored=no",
                deadline=deadline,
            )
            if still_clean and flags == _git(root, "ls-files", "-v", "-z", deadline=deadline):
                tree = committed
        if not tree:
            with tempfile.TemporaryDirectory(prefix="ethos-source-index-") as directory:
                environment = {"GIT_INDEX_FILE": str(Path(directory) / "index")}
                _git(root, "read-tree", commit, env=environment, deadline=deadline)
                _git(root, "add", "-A", env=environment, deadline=deadline)
                tree = _git(root, "write-tree", env=environment, deadline=deadline)
    if not is_object_id(commit) or not is_object_id(tree):
        message = "build_source_identity_invalid"
        raise ValueError(message)
    observed, observed_tree = _source_coordinates(root, commit, deadline=deadline)
    if observed != commit:
        message = "build_source_identity_changed"
        raise GitExecutionError(
            message,
            reason="head_changed_during_observation",
            cwd=root.resolve().as_posix(),
            observation={"expected_head": commit, "observed_head": observed},
        )
    if observed_tree != committed:
        message = "build_source_identity_changed"
        raise GitExecutionError(
            message,
            reason="tree_changed_during_observation",
            cwd=root.resolve().as_posix(),
            observation={"expected_tree": committed, "observed_tree": observed_tree},
        )
    return commit, tree


def _source_coordinates(root: Path, revision: str, *, deadline: float) -> tuple[str, str]:
    """Read HEAD and one tree relationship together through fresh native Git."""
    coordinates = _git(root, "rev-parse", "HEAD", f"{revision}^{{tree}}", deadline=deadline)
    values = coordinates.splitlines()
    if len(values) != 2 or not all(is_object_id(value) for value in values):
        message = "build_source_identity_invalid"
        raise ValueError(message)
    return values[0], values[1]


def _git(root: Path, *args: str, deadline: float, env: dict[str, str] | None = None) -> str:
    completed = run_git(root, *args, env=env, check=False, timeout=max(0.0, deadline - monotonic()))
    if completed.returncode:
        message = "build_source_identity_unavailable"
        raise ValueError(message)
    return completed.stdout.strip()
