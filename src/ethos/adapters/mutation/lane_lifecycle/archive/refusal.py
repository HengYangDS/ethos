"""What an archive failure carries: a refusal's own gaps, or the defect it really is."""

from ethos.contracts.codes.gaps import gap_code
from ethos.contracts.codes.gaps import registered
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import os_error_gap
from ethos.contracts.outcome import refused_gaps


def refusal_gaps(error: ValueError | OSError | TypeError) -> list[str]:
    """Return a refusal's gaps; raise an error that no registered code names.

    An `OSError` is named under `archive_operation_io_failed` by its errno, and an `OutcomeError`
    is a refusal by construction that keeps every gap it carries. Any other error is a refusal
    only when its message's code is registered (`commit_policy_invalid:must_be_table`,
    `openspec_show_invalid:<change>`, `git_effect_*`); otherwise it is a defect and is raised.
    """
    if isinstance(error, OSError):
        return [os_error_gap("archive_operation_io_failed", error)]
    if isinstance(error, OutcomeError):
        return list(refused_gaps(error))
    message = str(error)
    if not registered(gap_code(message)):
        raise error
    return [message]
