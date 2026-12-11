"""Results compose their parts without losing a cause or a verdict class."""

import errno

from ethos.adapters.process import ProcessExecutionError
from ethos.contracts.outcome import CAUSE_LIMIT
from ethos.contracts.outcome import CUT_MARK
from ethos.contracts.outcome import MESSAGE_LIMIT
from ethos.contracts.outcome import Outcome
from ethos.contracts.outcome import OutcomeError
from ethos.contracts.outcome import gate_outcome
from ethos.contracts.outcome import os_error_gap
from ethos.contracts.outcome import outcome_of
from ethos.contracts.outcome import refusal
from ethos.contracts.outcome import refused_gaps
from ethos.result import EthosResult

TIMEOUT = Outcome.part(
    "unknown",
    "gate_unknown:tests",
    ("gate_timeout:tests",),
    subject="tests",
    facts={"kind": "gate_timeout", "timeout_seconds": 30},
)


def test_combine_reduces_verdicts_and_keeps_every_part_in_order() -> None:
    lint = Outcome.part("block", "gate_failed:lint", ("quality_gate_failed:lint",), subject="lint")
    assert Outcome().combine(TIMEOUT).verdict == "unknown"
    combined = Outcome().combine(TIMEOUT, lint, Outcome.of("block", "expected_head_mismatch"))
    assert combined.verdict == "block"
    assert combined.gaps == (
        "gate_unknown:tests",
        "gate_timeout:tests",
        "gate_failed:lint",
        "quality_gate_failed:lint",
        "expected_head_mismatch",
    )
    assert combined.causes == (
        {
            "subject": "tests",
            "verdict": "unknown",
            "gaps": ["gate_unknown:tests", "gate_timeout:tests"],
            "kind": "gate_timeout",
            "timeout_seconds": 30,
        },
        {
            "subject": "lint",
            "verdict": "block",
            "gaps": ["gate_failed:lint", "quality_gate_failed:lint"],
        },
    )
    assert Outcome().combine() == Outcome() == Outcome.of("pass")
    assert Outcome.of("pass", "unmet", "unmet").gaps == ("unmet",)
    assert Outcome.of("pass", "unmet").verdict == "block"


def test_a_part_keeps_its_class_code_first_and_counts_what_it_omits() -> None:
    causes = (*(f"cause:{index}" for index in range(CAUSE_LIMIT + 2)), "gate_failed:x", "cause:0")
    part = Outcome.part("block", "gate_failed:x", causes, subject="x")
    assert part.gaps == ("gate_failed:x", *causes[:CAUSE_LIMIT])
    assert part.causes[0]["omitted_gap_count"] == 2
    assert "omitted_gap_count" not in TIMEOUT.causes[0]


def test_next_action_comes_from_a_part_that_carries_the_combined_verdict() -> None:
    waiting = Outcome.of("unknown", "a", next_action="wait")
    assert waiting.combine(Outcome.of("block", "b", next_action="repair b")).next_action == (
        "repair b"
    )
    assert waiting.combine(Outcome.of("block", "c")).next_action == "wait"


def test_errors_carry_every_gap_and_the_verdict_their_producer_declared() -> None:
    error = refusal("first", "second")
    assert isinstance(error, OutcomeError)
    assert isinstance(error, ValueError)
    assert str(error) == "first"
    assert outcome_of(error) == Outcome.of("block", "first", "second")
    assert outcome_of(refusal("late", verdict="unknown")).verdict == "unknown"
    timed_out = ProcessExecutionError("git_process_timed_out", reason="deadline", verdict="unknown")
    assert outcome_of(timed_out) == Outcome.of("unknown", "git_process_timed_out")
    assert str(timed_out) == "git_process_timed_out"
    observed = ProcessExecutionError(
        "lead", reason="r", observation={"required_gaps": ["a", "lead"]}
    )
    assert (outcome_of(observed).gaps, str(observed)) == (("a", "lead"), "lead")
    assert outcome_of(ValueError(" plain ")) == Outcome.of("block", "plain")
    assert outcome_of(RuntimeError()) == Outcome.of("block", "RuntimeError")


def test_one_conversion_builds_every_boundary_result() -> None:
    result = EthosResult.from_outcome("prove", TIMEOUT, fallback="ethos plan --changed --json")
    assert (result.verdict, result.state, result.required_gaps, result.next_action) == (
        "unknown",
        "unknown",
        TIMEOUT.gaps,
        "ethos plan --changed --json",
    )
    assert result.to_dict()["diagnostics"] == list(TIMEOUT.causes)
    declared = Outcome.of("block", "gap", next_action="repair the gap")
    assert EthosResult.from_outcome("x", declared, fallback="other").next_action == "repair the gap"
    chosen = EthosResult.from_outcome("x", declared, state="gapped", next_action="refresh")
    assert (chosen.state, chosen.next_action) == ("gapped", "refresh")


def test_a_caught_refusal_always_names_a_gap_and_an_os_error_names_no_path() -> None:
    """A reader that takes its verdict from the gaps never reads a refusal as a pass."""
    assert refused_gaps(refusal("first_gap", "second_gap")) == ("first_gap", "second_gap")
    assert refused_gaps(ValueError("plain_gap")) == ("plain_gap",)
    # A refusal that carries no gap is named by its class, as an error without a message is.
    assert refused_gaps(refusal()) == ("OutcomeError",)
    assert refused_gaps(ValueError()) == ("ValueError",)
    denied = PermissionError(errno.EACCES, "Permission denied", "/host/store")
    assert os_error_gap("store_unreadable", denied) == "store_unreadable:EACCES"
    assert os_error_gap("store_unreadable", OSError("no number")) == "store_unreadable"


def _failed(action_id: str, **diagnostic: object) -> dict[str, object]:
    return {
        "action_id": action_id,
        "verdict": "block",
        "diagnostics": [{"kind": "gate_runner_error", "required_gaps": [], **diagnostic}],
    }


def test_a_failed_check_keeps_the_message_from_its_error_before_its_stderr() -> None:
    """The result names the gate's own reason; the artifact keeps the whole stream."""
    part = gate_outcome(
        [_failed("release-sbom", error="ProcessExecutionError: refused", stderr="second choice")]
    ).causes[0]
    assert part["message"] == "ProcessExecutionError: refused"
    assert part["gaps"] == ["gate_failed:release-sbom"]


def test_a_failed_check_falls_back_to_its_first_stderr_line_and_cuts_a_long_one() -> None:
    part = gate_outcome([_failed("lint", stderr="\n  boom: hook_runtime  \nmore detail")]).causes[0]
    assert part["message"] == "boom: hook_runtime"
    long_error = gate_outcome([_failed("lint", error="x" * (MESSAGE_LIMIT + 80))]).causes[0]
    assert long_error["message"] == "x" * MESSAGE_LIMIT + CUT_MARK


def test_a_four_kibibyte_stderr_keeps_a_bounded_message() -> None:
    """The record stays small; the uncapped stream stays in the artifact."""
    message = gate_outcome([_failed("tests", stderr="x" * 4096)]).causes[0]["message"]
    assert isinstance(message, str)
    assert message == "x" * MESSAGE_LIMIT + CUT_MARK
    assert len(message) == MESSAGE_LIMIT + len(CUT_MARK)


def test_a_check_whose_own_stderr_holds_the_reason_keeps_its_message() -> None:
    """When no diagnostic carries the reason, the check's own stream is read instead."""
    check = {**_failed("local-install-smoke"), "stderr": "hook_runtime_source_unavailable"}
    assert gate_outcome([check]).causes[0]["message"] == "hook_runtime_source_unavailable"


def test_a_provider_report_on_stdout_is_not_a_failed_check_message() -> None:
    """A gate's JSON report is how it passed, not why it failed."""
    part = gate_outcome([_failed("local-install-smoke", stdout='{"verdict": "pass"}')]).causes[0]
    assert "message" not in part
