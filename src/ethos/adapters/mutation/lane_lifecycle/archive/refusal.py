"""What an archive failure carries: a refusal's own gaps, or the defect it really is."""

from ethos.contracts.codes.gaps import names_registered_code
from ethos.contracts.outcome import os_error_gap
from ethos.contracts.outcome import refused_gaps


def refusal_gaps(error: ValueError | OSError | TypeError) -> list[str]:
    """Return a refusal's gaps; raise any other `ValueError` or `TypeError` as the defect it is.

    An `OSError` is named under `archive_operation_io_failed` by its errno. The refusal the
    archive graph raises carries a registered code (`OutcomeError`, or a plain error whose message
    opens with a code-shaped registered code such as `commit_policy_invalid:must_be_table`); any
    other `ValueError` or `TypeError` is a defect, not a refusal, and is raised.
    """
    if isinstance(error, OSError):
        return [os_error_gap("archive_operation_io_failed", error)]
    if not names_registered_code(str(error)):
        raise error
    return list(refused_gaps(error))
