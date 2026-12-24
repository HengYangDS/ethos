"""Read one GitLab job by its id, and post its retry, through the provider's own signed-in CLI.

An answer that is refused, late or malformed is None and is never read as a state. A job's status
word is kept as the provider writes it: whether the job may be retried is decided by that word,
and `state` is only its meaning in the table that the hosted runs use.
"""

from typing import TYPE_CHECKING

from ethos.adapters.mutation.publication.forge import forge_coordinates
from ethos.adapters.mutation.publication.forge import provider_answer
from ethos.adapters.mutation.publication.hosted_runs import run_state

if TYPE_CHECKING:
    from pathlib import Path


def read_job(root: Path, url: str, job: int) -> dict[str, object] | None:
    """Read the job, or None when the forge gave no usable answer about it."""
    answer = _job(provider_answer(root, "gitlab", ("glab", "api", _path(url, job)), url))
    return answer if answer is not None and answer["id"] == job else None


def post_retry(root: Path, url: str, job: int) -> dict[str, object] | None:
    """Ask the forge once to retry the job and read the new job; None may have taken effect."""
    command = ("glab", "api", "-X", "POST", f"{_path(url, job)}/retry")
    return _job(provider_answer(root, "gitlab", command, url))


def _path(url: str, job: int) -> str:
    return f"projects/{forge_coordinates(url)['project']}/jobs/{job}"


def _job(answer: object) -> dict[str, object] | None:
    """Project the members this module promises; an answer that lacks one is no job."""
    if not isinstance(answer, dict):
        return None
    commit, pipeline = answer.get("commit"), answer.get("pipeline")
    head = commit.get("id") if isinstance(commit, dict) else None
    run = pipeline.get("id") if isinstance(pipeline, dict) else None
    identity, word = answer.get("id"), answer.get("status")
    if not (isinstance(identity, int) and isinstance(run, int)):
        return None
    if not (isinstance(head, str) and isinstance(word, str) and head and word):
        return None
    return {
        "id": identity,
        "name": str(answer.get("name") or ""),
        "status": word,
        "state": run_state(answer),
        "head": head,
        "pipeline": run,
    }
