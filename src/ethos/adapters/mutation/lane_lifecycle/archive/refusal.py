"""What an archive failure carries: a refusal's own gaps, or the defect it really is."""

from ethos.contracts.codes.gaps import gap_code
from ethos.contracts.codes.gaps import registered
from ethos.contracts.outcome import os_error_gap
from ethos.contracts.outcome import refused_gaps


def refusal_gaps(error: ValueError | OSError | TypeError) -> list[str]:
    """Return a refusal's gaps; raise any error whose message names no registered code."""
    # An `OSError` is named under `archive_operation_io_failed` by its errno and a `ValueError`
    # keeps its own gaps. A `TypeError` is a refusal only when its message names a registered
    # code (`commit_policy_invalid:must_be_table`, `openspec_show_invalid:<change>`); any other
    # error class is a defect, which the caller must see rather than have reported as residue.
    if isinstance(error, OSError):
        return [os_error_gap("archive_operation_io_failed", error)]
    if isinstance(error, ValueError):
        return list(refused_gaps(error))
    message = str(error)
    if not registered(gap_code(message)):
        raise error
    return [message]
