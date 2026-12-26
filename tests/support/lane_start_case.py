"""One Work Lane start case: its fixed date, and what a test observes after it."""

from datetime import UTC
from datetime import datetime
from typing import TYPE_CHECKING
from typing import override

from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.status.bindings import leases_by_branch

if TYPE_CHECKING:
    from pathlib import Path

HOLDER = "agent:claude:session:local_test"
COMMAND = "/runtime/python -B -I -m ethos.cli"
NOW = datetime.now(UTC)
BRANCH = f"work/{NOW:%Y%m%d}-feature"
REFUSAL = "lane_start_failed"


def refuse_start(*_args: object, message: str = REFUSAL, **_kwargs: object) -> None:
    """Fail one start step with a registered code, whichever entry point is replaced."""
    raise ValueError(message)


class StartClock(datetime):
    """Hold the lane date fixed so a run crossing UTC midnight keeps one lane identity."""

    @classmethod
    @override
    def now(cls, tz=None):
        return NOW.astimezone(tz)


def observe_start_state(repo: Path, target: Path) -> tuple[str, bool, dict[str, object] | None]:
    """Return the lane's ref head, whether its worktree exists, and the Lease it holds."""
    return ref_head(repo, BRANCH), target.exists(), leases_by_branch(repo).get(BRANCH)
