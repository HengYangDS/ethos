"""What an archive failure carries: a refusal's own gaps, or the defect it really is."""

from ethos.contracts.codes.gaps import code_shaped
from ethos.contracts.codes.gaps import gap_code
from ethos.contracts.codes.gaps import registered
from ethos.contracts.outcome import os_error_gap
from ethos.contracts.outcome import refused_gaps


def refusal_gaps(error: ValueError | OSError | TypeError) -> list[str]:
    """Return a refusal's gaps; raise a `TypeError` whose message no registered code shapes.

    An `OSError` is named under `archive_operation_io_failed` by its errno. A `ValueError` is a
    refusal by the archive graph's convention and keeps every gap it carries, including the plain
    `ValueError(message)` that `git_effects` raises with git's own stderr. A `TypeError` is a
    refusal only when its message opens with a code-shaped registered code
    (`commit_policy_invalid:must_be_table`); otherwise it is a defect and is raised.
    """
    if isinstance(error, OSError):
        return [os_error_gap("archive_operation_io_failed", error)]
    if isinstance(error, TypeError):
        code = gap_code(str(error))
        if not (code_shaped(code) and registered(code)):
            raise error
    return list(refused_gaps(error))
