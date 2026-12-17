"""Refuse a failed Git command with its own message.

A leaf module on purpose: the modules that refuse Git commands also depend on the readings and
effects built above them, so a home in either would close a cycle.
"""

from typing import TYPE_CHECKING
from typing import Any
from typing import NoReturn

from ethos.contracts.outcome import Outcome
from ethos.contracts.outcome import OutcomeError

if TYPE_CHECKING:
    import subprocess


def git_effect_diagnostic(error: BaseException) -> str:
    """Return the Git message an effect refusal carries, or the error's own text."""
    observation = error.observation if isinstance(error, OutcomeError) else {}
    stderr = observation.get("stderr")
    return stderr if isinstance(stderr, str) and stderr else str(error)


def refuse_git(code: str, completed: subprocess.CompletedProcess[Any]) -> NoReturn:
    """Raise one registered refusal, keeping Git's own stderr as its diagnostic."""
    observation = {
        "stderr": completed.stderr.strip(),
        "returncode": completed.returncode,
    }
    raise OutcomeError(Outcome.of("block", code), observation=observation)
