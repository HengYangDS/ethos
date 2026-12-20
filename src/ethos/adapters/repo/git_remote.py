"""Git remote availability observation without mutating state."""

import subprocess
from typing import TYPE_CHECKING

from ethos.adapters.repo.git import git_stdout
from ethos.adapters.repo.git import run_network_git
from ethos.repository.paradigm.parameters import seconds

if TYPE_CHECKING:
    from pathlib import Path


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
