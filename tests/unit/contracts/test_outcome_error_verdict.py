"""What a failure's own facts say about its verdict: an unconfirmed write, or a block."""

import sqlite3

import pytest

from ethos.adapters.store.state.lease.lifecycle.transitions import CommitUncertainError
from ethos.contracts.outcome import Outcome
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import error_verdict
from ethos.contracts.outcome import refusal
from ethos.contracts.outcome import refuse


@pytest.mark.parametrize(
    ("gaps", "verdict"),
    [
        ((), "block"),
        (("lane_start_failed",), "block"),
        (("lease_commit_uncertain:work/example",), "unknown"),
        (("lease_commit_uncertain",), "unknown"),
        (("work_lane_lease_unknown:work/example",), "unknown"),
        (("lease_commit_uncertain:work/example", "lane_start_ref_cleanup_failed"), "block"),
    ],
)
def test_a_refusal_reads_unknown_only_when_every_gap_is_unconfirmed(
    gaps: tuple[str, ...], verdict: str
):
    """One confirmed gap makes the refusal a block, however many unconfirmed gaps it carries."""
    assert error_verdict(refusal(*gaps)) == verdict


def test_an_unconfirmed_commit_error_reads_unknown_from_its_own_message():
    """The store's own unconfirmed-commit error is unknown without being an `OutcomeError`."""
    error = CommitUncertainError("work/example", sqlite3.OperationalError("disk I/O error"))

    assert error_verdict(error) == "unknown"


def test_a_declared_block_whose_gaps_are_unconfirmed_still_reads_unknown():
    """The verdict follows the gaps when they say the write's outcome is unconfirmed."""
    declared = OutcomeError(Outcome.of("block", "lease_commit_uncertain:work/example"))

    assert error_verdict(declared) == "unknown"


def test_a_declared_unknown_stays_unknown_beside_a_confirmed_gap():
    """A caller that already declares unknown is not turned into a block by its other gaps."""
    declared = refusal("lane_start_failed", verdict="unknown")

    assert error_verdict(declared) == "unknown"


def test_a_declared_unknown_keeps_its_cause_chained():
    """`refuse` records the cause it is given, and the verdict still reads from the gaps."""
    cause = sqlite3.OperationalError("disk I/O error")
    with pytest.raises(OutcomeError) as raised:
        refuse("lease_commit_uncertain:work/example", cause=cause, verdict="unknown")

    assert error_verdict(raised.value) == "unknown"
    assert raised.value.__cause__ is cause
