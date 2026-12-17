"""What a failure's own facts say about its verdict: an unconfirmed write, or a block."""

import pytest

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
        (("lease_commit_uncertain:work/example", "lane_start_ref_cleanup_failed"), "unknown"),
    ],
)
def test_any_unconfirmed_gap_keeps_the_refusal_unknown(gaps: tuple[str, ...], verdict: str):
    """One unconfirmed write makes the effect's fate unread, whatever else the error names."""
    assert error_verdict(refusal(*gaps)) == verdict


@pytest.mark.parametrize(
    "error",
    [
        OSError("a path no result prints"),
        RuntimeError("some prose"),
        RuntimeError(""),
        ValueError("lane_start_failed;lane_start_base_commit_untrusted"),
    ],
)
def test_an_error_without_an_unconfirmed_gap_reads_block(error: BaseException):
    """A plain error blocks: only a registered unconfirmed write may read unknown."""
    assert error_verdict(error) == "block"


def test_an_unconfirmed_commit_message_reads_unknown_outside_an_outcome_error():
    """The store's own error is a `RuntimeError` whose message is the registered code."""
    assert error_verdict(RuntimeError("lease_commit_uncertain:work/example")) == "unknown"


def test_a_declared_block_whose_gaps_are_unconfirmed_still_reads_unknown():
    """The verdict follows the gaps when they say the write's outcome is unconfirmed."""
    declared = OutcomeError(Outcome.of("block", "lease_commit_uncertain:work/example"))

    assert error_verdict(declared) == "unknown"


def test_a_declared_unknown_stays_unknown_beside_a_confirmed_gap():
    """A caller that already declares unknown is not turned into a block by its other gaps."""
    declared = refusal("lane_start_failed", verdict="unknown")

    assert error_verdict(declared) == "unknown"


def test_a_declared_unknown_keeps_its_cause_chained():
    """`refuse` keeps the verdict it is given, which a confirmed gap alone would not give."""
    cause = RuntimeError("the failed apply")
    with pytest.raises(OutcomeError) as raised:
        refuse("lane_start_failed", cause=cause, verdict="unknown")

    assert raised.value.outcome.verdict == "unknown"
    assert raised.value.__cause__ is cause
    assert error_verdict(raised.value) == "unknown"


def test_a_declared_unknown_without_a_cause_still_declares_it():
    """The cause is optional, and its absence does not change the declared verdict."""
    with pytest.raises(OutcomeError) as raised:
        refuse("lane_start_failed", verdict="unknown")

    assert raised.value.outcome.verdict == "unknown"
    assert raised.value.__cause__ is None
