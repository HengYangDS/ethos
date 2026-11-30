"""Git IO adapter — subprocess primitives for reading Git facts.

The impure IO shell for Git: every function shells out to `git`. Product domain
code stays pure and is fed these facts by the surface/orchestration layer.
"""

import os
import posixpath
import shutil
import subprocess
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING
from typing import Any
from typing import Literal
from typing import overload

import ethos.adapters.process as process_adapter
from ethos.adapters.repo.invocation_facts import invocation_fact
from ethos.adapters.repo.invocation_facts import retain
from ethos.adapters.repo.invocation_facts import reused
from ethos.adapters.repo.invocation_facts import sharing_key
from ethos.repository.paradigm.parameters import seconds

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime

    from ethos.contracts.verdict import Verdict

_GIT_IDENTITY_ENV = (
    "GIT_AUTHOR_NAME",
    "GIT_AUTHOR_EMAIL",
    "GIT_COMMITTER_NAME",
    "GIT_COMMITTER_EMAIL",
)
GIT_EXECUTABLE_UNAVAILABLE = "git_executable_unavailable"
GIT_PROCESS_SPAWN_FAILED = "git_process_spawn_failed"
GIT_PROCESS_TIMED_OUT = "git_process_timed_out"


class GitExecutionError(process_adapter.ProcessExecutionError):
    """Stable failure boundary for resolving or spawning the Git executable."""

    def __init__(self, code: str, *, verdict: Verdict | None = None, **details: Any) -> None:
        # A Git command that ran out of time observed nothing, so its facts are unknown.
        declared = verdict or ("unknown" if code == GIT_PROCESS_TIMED_OUT else "block")
        super().__init__(code, verdict=declared, **details)


def _git_config_overlay(*environments: Mapping[str, str]) -> dict[str, str]:
    """Validate and join explicit indexed Git configuration."""
    invalid = "git_config_overlay_invalid"
    entries: list[tuple[str, str]] = []
    for environment in environments:
        indexed = {
            key
            for key in environment
            if key == "GIT_CONFIG_COUNT" or key.startswith(("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_"))
        }
        if not indexed:
            continue
        count = environment.get("GIT_CONFIG_COUNT", "")
        if not count.isdecimal():
            raise ValueError(invalid)
        expected = {"GIT_CONFIG_COUNT"} | {
            f"GIT_CONFIG_{field}_{index}"
            for index in range(int(count))
            for field in ("KEY", "VALUE")
        }
        if indexed != expected:
            raise ValueError(invalid)
        for index in range(int(count)):
            key = environment[f"GIT_CONFIG_KEY_{index}"]
            value = environment[f"GIT_CONFIG_VALUE_{index}"]
            if not key or not value or (key == "safe.directory" and value == "*"):
                raise ValueError(invalid)
            entries.append((key, value))
    merged = {"GIT_CONFIG_COUNT": str(len(entries))}
    for index, (key, value) in enumerate(entries):
        merged[f"GIT_CONFIG_KEY_{index}"] = key
        merged[f"GIT_CONFIG_VALUE_{index}"] = value
    return merged


def git_executable(environment: Mapping[str, str]) -> str:
    """Resolve one absolute Git executable from the exact execution environment."""
    executable = shutil.which("git", path=environment.get("PATH"))
    if executable is None:
        raise GitExecutionError(
            GIT_EXECUTABLE_UNAVAILABLE,
            reason="not_found_on_effective_path",
        )
    resolved = Path(executable).resolve()
    if not resolved.is_file():
        raise GitExecutionError(
            GIT_EXECUTABLE_UNAVAILABLE,
            reason="resolved_executable_invalid",
        )
    return resolved.as_posix()


@overload
def run_git(
    root: Path,
    *args: str,
    check: bool = True,
    env: Mapping[str, str] | None = None,
    stdin: str | None = None,
    text: Literal[True] = True,
    observation: bool = False,
    timeout: float | None = None,
    spool_stdout: bool = False,
) -> subprocess.CompletedProcess[str]: ...


@overload
def run_git(
    root: Path,
    *args: str,
    check: bool = True,
    env: Mapping[str, str] | None = None,
    stdin: bytes | None = None,
    text: Literal[False],
    observation: bool = False,
    timeout: float | None = None,
    spool_stdout: bool = False,
) -> subprocess.CompletedProcess[bytes]: ...


def run_git(
    root: Path,
    *args: str,
    check: bool = True,
    env: Mapping[str, str] | None = None,
    stdin: str | bytes | None = None,
    text: bool = True,
    observation: bool = False,
    timeout: float | None = None,
    spool_stdout: bool = False,
) -> subprocess.CompletedProcess[Any]:
    """Run one Git command and preserve the complete subprocess result."""
    effective_env = git_environment(env=env, observation=observation)
    command = (git_executable(effective_env), *args)
    if timeout is not None and timeout <= 0:
        raise _timeout_error(root, command, subprocess.TimeoutExpired(command, timeout))
    key = sharing_key(
        root,
        args,
        text=text,
        observation=observation,
        config=_git_config_overlay(effective_env),
        stdin=stdin.encode("utf-8") if isinstance(stdin, str) else stdin,
        env=env,
        spool_stdout=spool_stdout,
    )
    if (earlier := reused(key)) is not None:
        return earlier
    try:
        result = process_adapter.run_command(
            root,
            command,
            check=check,
            text=text,
            env=effective_env,
            inherit_environment=False,
            stdin=stdin,
            timeout=timeout,
            spool_stdout=spool_stdout,
        )
    except subprocess.TimeoutExpired as error:
        raise _timeout_error(root, command, error) from error
    except process_adapter.ProcessExecutionError as error:
        raise GitExecutionError(
            GIT_PROCESS_SPAWN_FAILED,
            reason=error.reason,
            command=error.command,
            cwd=error.cwd,
            cause=error.cause,
        ) from error
    retain(key, result)
    return result


def git_environment(
    *, env: Mapping[str, str] | None = None, observation: bool = False
) -> dict[str, str]:
    """Bind all native Git consumers to the same isolated configuration owner."""
    if observation and env:
        message = "git_observation_environment_override_forbidden"
        raise ValueError(message)
    config_overlay = _git_config_overlay(os.environ, env or {})
    effective_env = (
        {"PATH": os.environ.get("PATH", os.defpath)}
        if observation
        else {
            key: value
            for key, value in os.environ.items()
            if (not key.startswith("GIT_") or key in _GIT_IDENTITY_ENV)
            and not (key.startswith("ETHOS_") and key.endswith("_TRANSITION"))
        }
    )
    effective_env.update(
        {
            "LC_ALL": "C",
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_ATTR_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
            **(env or {}),
            **config_overlay,
        }
    )
    return effective_env


def _timeout_error(
    root: Path, command: tuple[str, ...], error: subprocess.TimeoutExpired
) -> GitExecutionError:
    """Keep one deadline failure shape for expired and already-running queries."""
    return GitExecutionError(
        GIT_PROCESS_TIMED_OUT,
        reason="deadline_exceeded",
        command=command,
        cwd=root.resolve().as_posix(),
        cause=str(error),
        observation={
            "timeout_seconds": error.timeout,
            **{
                name: value.decode(errors="replace") if isinstance(value, bytes) else value or ""
                for name, value in (("stdout", error.stdout), ("stderr", error.stderr))
            },
        },
    )


def run_network_git(
    root: Path,
    *args: str,
    check: bool = False,
    timeout: float | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run network Git with effective credential configuration but no ref overlays.

    Remote publication needs the user's effective credential helpers, SSH
    transport, and explicitly selected global/system config.  It must not inherit
    repository/ref/index overrides or command-line ``GIT_CONFIG_COUNT`` entries
    that could redirect the exact effect away from ``root``.
    """
    effective_env = dict(os.environ)
    for key in tuple(effective_env):
        if key in {
            "GIT_DIR",
            "GIT_WORK_TREE",
            "GIT_INDEX_FILE",
            "GIT_OBJECT_DIRECTORY",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES",
            "GIT_NAMESPACE",
            "GIT_CONFIG_COUNT",
        } or key.startswith(("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_")):
            effective_env.pop(key, None)
    effective_env.update(
        {
            "LC_ALL": "C",
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_TERMINAL_PROMPT": "0",
        }
    )
    command = (git_executable(effective_env), *args)
    try:
        return process_adapter.run_command(
            root,
            command,
            text=True,
            check=check,
            env=effective_env,
            inherit_environment=False,
            timeout=timeout,
        )
    except process_adapter.ProcessExecutionError as error:
        raise GitExecutionError(
            GIT_PROCESS_SPAWN_FAILED,
            reason=error.reason,
            command=error.command,
            cwd=error.cwd,
            cause=error.cause,
        ) from error


def repository_root(root: Path) -> Path:
    """Return the resolved Git worktree root for ``root``."""
    return Path(git_stdout_checked(root, "rev-parse", "--show-toplevel")).resolve()


def is_ancestor(
    root: Path, ancestor: str, descendant: str, *, environment: Mapping[str, str] | None = None
) -> bool:
    """Return whether ``ancestor`` reaches ``descendant`` in Git history."""
    asked = run_git(
        root, "merge-base", "--is-ancestor", ancestor, descendant, check=False, env=environment
    )
    return asked.returncode == 0


def current_branch(root: Path) -> str:
    """Return the current branch, or an empty string when HEAD is detached."""
    return git_stdout(root, "branch", "--show-current")


def current_head(root: Path) -> str:
    """Return the current HEAD sha, or 'untracked' if not a resolvable ref."""
    return current_tracked_head(root) or "untracked"


def current_tracked_head(root: Path) -> str:
    """Return the current HEAD sha, or '' when untracked."""
    return git_stdout(root, "rev-parse", "HEAD")


def ref_head(
    root: Path,
    ref: str,
    expected: str = "",
    *,
    environment: Mapping[str, str] | None = None,
) -> str:
    """Resolve one ref, preserving the width of an expected null object ID."""
    completed = run_git(root, "rev-parse", "--verify", ref, check=False, env=environment)
    if completed.returncode == 0:
        return completed.stdout.strip()
    return expected if expected and not set(expected) - {"0"} else "0" * len(expected)


def current_tree(
    root: Path,
    head: str = "HEAD",
    *,
    environment: Mapping[str, str] | None = None,
) -> str:
    """Return the exact tree for a Git revision, or an empty string on failure."""
    completed = run_git(
        root,
        "rev-parse",
        f"{head}^{{tree}}",
        check=False,
        env=environment,
    )
    return completed.stdout.strip() if completed.returncode == 0 else ""


def git_stdout_checked(root: Path, *args: str) -> str:
    """Run `git <args>` in root and return stdout, raising on failure."""
    completed = run_git(root, *args)
    return completed.stdout.rstrip("\n")


def git_stdout(root: Path, *args: str) -> str:
    """Run `git <args>` in root and return stripped stdout, or '' on failure."""
    completed = run_git(root, *args, check=False)
    return completed.stdout.strip() if completed.returncode == 0 else ""


def ref_progress(root: Path, ref: str, *, observed_at: datetime) -> dict[str, object]:
    """Project recent ref progress from Git's native reflog."""
    output = git_stdout(root, "reflog", "show", "--date=unix", "--format=%H%x00%gD", ref)
    entries: list[tuple[str, int]] = []
    for line in output.splitlines():
        head, _, selector = line.partition("\0")
        timestamp = selector.removeprefix(f"{ref}@{{").removesuffix("}")
        if head and timestamp.isdigit():
            entries.append((head, int(timestamp)))
    timestamps = [
        timestamp for (new, timestamp), (old, _) in pairwise(entries) if is_ancestor(root, old, new)
    ]
    result: dict[str, object] = {
        "observation": "git_reflog",
        "ref": ref,
        "advance_count": len(timestamps),
        "interval_seconds": None,
        "latest_interval_seconds": None,
        "latest_advance_age_seconds": None,
        "advances_per_hour": None,
    }
    if timestamps:
        interval = max(timestamps) - min(timestamps)
        result.update(
            interval_seconds=interval,
            latest_interval_seconds=timestamps[0] - timestamps[1] if len(timestamps) > 1 else None,
            latest_advance_age_seconds=max(0, int(observed_at.timestamp()) - max(timestamps)),
            advances_per_hour=len(timestamps) * 3600 / interval if interval else 0.0,
        )
    return result


def committed_file_text(root: Path, ref: str, path: str) -> str:
    """Return a tracked file's text from a committed tree, or '' when unavailable."""
    return git_stdout(root, "show", f"{ref}:{path}") if ref else ""


def committed_path_state(root: Path, commit: str, value: str) -> str:
    """Return '' for one regular file at a relative path of a commit's tree, else what is wrong."""
    path = posixpath.normpath(value)
    if "\0" in value or path in {".", ".."} or path.startswith(("/", "../")):
        return "missing" if "\0" in value else "not_regular" if path == "." else "path_escape"
    read = _literal_read(root, "ls-tree", "-z", commit, "--", path)
    mode, _, name = (read.stdout if read.returncode == 0 else "").rstrip("\0").partition("\t")
    if name != path:
        return "not_regular" if name else "missing"
    return "" if mode.split()[0] in {"100644", "100755"} else "not_regular"


def committed_file_bytes(
    root: Path,
    ref: str,
    path: str,
    *,
    environment: dict[str, str] | None = None,
) -> bytes:
    """Return exact tracked bytes from one committed tree, or ``b''`` on failure."""
    if not ref:
        return b""
    completed = run_git(
        root,
        "show",
        f"{ref}:{path}",
        check=False,
        env=environment,
        text=False,
    )
    return completed.stdout if completed.returncode == 0 else b""


def remote_tracking_sync(root: Path, branch: str, remote: str) -> dict[str, object]:
    """Project local HEAD versus the local remote-tracking ref without network IO."""
    branch_name = branch.strip()
    remote_name = remote.strip()
    remote_ref = f"{remote_name}/{branch_name}" if branch_name else remote_name
    result: dict[str, object] = {
        "kind": "git_remote_tracking_sync",
        "remote": remote_name,
        "branch": branch_name,
        "remote_ref": remote_ref,
        "local_head": current_tracked_head(root),
        "remote_head": "",
        "ahead": 0,
        "behind": 0,
        "available": False,
        "blocking": False,
        "required_gaps": [],
    }
    if not branch_name:
        return {
            **result,
            "state": "branch_unknown",
            "advisory_gaps": ["remote_tracking_branch_unknown"],
        }
    remote_head = git_stdout(root, "rev-parse", "--verify", remote_ref)
    if not remote_head:
        return {
            **result,
            "state": "remote_tracking_missing",
            "advisory_gaps": [f"remote_tracking_missing:{remote_ref}"],
        }
    counts = git_stdout(root, "rev-list", "--left-right", "--count", f"{remote_ref}...HEAD")
    try:
        behind_text, ahead_text = counts.split()[:2]
        behind, ahead = int(behind_text), int(ahead_text)
    except IndexError, ValueError:
        behind = ahead = 0
    state = (
        "diverged"
        if ahead and behind
        else "local_ahead"
        if ahead
        else "local_behind"
        if behind
        else "synchronized"
    )
    result.update(
        state=state,
        remote_head=remote_head,
        ahead=ahead,
        behind=behind,
        available=True,
        advisory_gaps=[]
        if state == "synchronized"
        else [f"remote_tracking_{state}:{remote_ref}:{ahead}:{behind}"],
    )
    return result


def git_common_dir(root: Path) -> str:
    """Return the resolved git common dir (shared across worktrees), or ''."""
    return invocation_fact(
        (
            "git-common-dir",
            str(root.resolve()),
            tuple(sorted(_git_config_overlay(os.environ).items())),
        ),
        lambda: _observed_common_dir(root),
    )


def _observed_common_dir(root: Path) -> str:
    common_dir = git_stdout(root, "rev-parse", "--git-common-dir")
    if not common_dir:
        return ""
    return (root / common_dir).resolve().as_posix()


def git_files(root: Path, *patterns: str, check: bool = False) -> list[str]:
    """Read native NUL file inventory; callers select source scope and failure enforcement."""
    completed = run_git(root, "ls-files", "-z", *patterns, check=check)
    if completed.returncode:
        return []
    return list(dict.fromkeys(filter(None, completed.stdout.split("\0"))))


def ignored_paths(root: Path, paths: tuple[str, ...]) -> set[str]:
    """Observe exact path membership in one fresh read; unavailable data raises."""
    if not paths:
        return set()
    invalid = "git_ignore_observation_unavailable"
    if any("\0" in path for path in paths):
        raise ValueError(invalid)
    arguments = ("check-ignore", "--stdin", "-z")
    payload = "\0".join((*paths, ""))
    result = run_git(root, *arguments, stdin=payload, check=False, observation=True)
    if result.returncode == 1 and not result.stdout:
        return set()
    ignored = set(result.stdout.removesuffix("\0").split("\0"))
    if result.returncode or not result.stdout.endswith("\0") or not ignored <= set(paths):
        raise ValueError(invalid)
    return ignored


def tracked_paths(root: Path) -> tuple[str, ...]:
    """Return every index-tracked path exactly, without Git path quoting."""
    completed = run_git(root, "ls-files", "-z", check=False, text=False, observation=True)
    if completed.returncode:
        return ()
    return tuple(
        raw.decode("utf-8", errors="surrogateescape")
        for raw in completed.stdout.split(b"\0")
        if raw
    )


def tracked_subset(root: Path, paths: tuple[str, ...]) -> frozenset[str]:
    """Return the exact paths that the index or HEAD tracks; an unreadable index raises."""
    if not paths:
        return frozenset()
    index = _literal_read(root, "ls-files", "-z", "--", *paths)
    if index.returncode:
        message = "git_tracked_observation_unavailable"
        raise ValueError(message)
    # A repository without commits has no HEAD; its index is then the only tracker.
    head = _literal_read(root, "ls-tree", "-z", "-r", "--name-only", "HEAD", "--", *paths)
    listed = {*index.stdout.split("\0"), *(head.stdout.split("\0") if not head.returncode else ())}
    return frozenset(listed.intersection(paths))


def _literal_read(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return run_git(root, "--literal-pathspecs", *args, check=False, observation=True)


def remote_availability(
    root: Path, remote: str, *, timeout_seconds: float | None = None
) -> dict[str, object]:
    """Probe whether a configured Git remote is reachable without mutating state."""
    result = remote_availability_not_probed(root, remote)
    if result["state"] == "unconfigured":
        return result
    try:
        completed = run_network_git(
            root,
            "ls-remote",
            "--exit-code",
            remote,
            timeout=seconds("git", timeout_seconds),
        )
    except subprocess.TimeoutExpired as exc:
        return result | {
            "state": "unavailable",
            "reason": "timeout",
            "stderr": str(exc),
            "advisory_gaps": [f"remote_unavailable:{remote}"],
        }
    if completed.returncode == 0:
        return result | {
            "state": "available",
            "available": True,
            "advisory_gaps": [],
        }
    return result | {
        "state": "unavailable",
        "reason": "ls_remote_failed",
        "exit_code": completed.returncode,
        "stderr": completed.stderr.strip(),
        "advisory_gaps": [f"remote_unavailable:{remote}"],
    }


def remote_availability_not_probed(root: Path, remote: str) -> dict[str, object]:
    """Describe a configured remote without performing a network reachability probe."""
    url = git_stdout(root, "remote", "get-url", remote)
    result: dict[str, object] = {
        "kind": "git_remote_availability",
        "remote": remote,
        "state": "unconfigured",
        "available": False,
        "blocking": False,
        "required_gaps": [],
        "advisory_gaps": [f"remote_unconfigured:{remote}"],
    }
    if url:
        result.update(url=url, state="not_probed", advisory_gaps=[])
    return result
