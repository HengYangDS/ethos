"""Closed verdict algebra shared by every decision boundary."""

from collections.abc import Mapping
from typing import Literal

Verdict = Literal["pass", "block", "unknown"]
_VERDICTS: dict[object, Verdict] = {
    "pass": "pass",
    "block": "block",
    "unknown": "unknown",
}


def _items(value: object) -> tuple[object, ...]:
    return tuple(value) if isinstance(value, (list, tuple)) else (value,) if value else ()


def _has_adverse_diagnostic(value: object) -> bool:
    return any(
        isinstance(item, Mapping) and str(item.get("severity", "")).lower() in {"warning", "error"}
        for item in _items(value)
    )


def close_verdict(
    verdict: Verdict,
    required_gaps: tuple[str, ...] = (),
    warnings: tuple[str, ...] = (),
) -> Verdict:
    """Prevent unmet conditions or warnings from remaining a nominal pass."""
    if warnings:
        return "block"
    return "block" if verdict == "pass" and required_gaps else verdict


def observation_verdict(
    *,
    ok: bool | None,
    required_gaps: tuple[str, ...] = (),
    warnings: tuple[str, ...] = (),
) -> Verdict:
    """Close one local observation without inventing facts for an absent result."""
    candidate: Verdict = "pass" if ok is True else "block" if ok is False else "unknown"
    return close_verdict(candidate, required_gaps, warnings)


def report_verdict(report: Mapping[str, object]) -> Verdict:
    """Reduce one explicit report; an absent or invalid verdict stays unknown."""
    gaps = tuple(str(item) for item in _items(report.get("required_gaps")))
    warnings = (
        ("reported_warning",)
        if _items(report.get("warnings")) or _has_adverse_diagnostic(report.get("diagnostics"))
        else ()
    )
    raw = report.get("verdict")
    declared = _VERDICTS.get(raw, "unknown") if isinstance(raw, str) else "unknown"
    return close_verdict(declared, gaps, warnings)


def execution_succeeded(report: Mapping[str, object]) -> bool:
    """Require actual zero exit and a closed passing result, not a claimed status alone."""
    return (
        type(report.get("exit_code")) is int
        and report["exit_code"] == 0
        and report_verdict(report) == "pass"
    )


def reduce_verdicts(
    *verdicts: Verdict,
    required_gaps: tuple[str, ...] = (),
    warnings: tuple[str, ...] = (),
) -> Verdict:
    """Reduce independent verdicts with block before unknown before pass."""
    candidate: Verdict = (
        "block"
        if "block" in verdicts
        else "unknown"
        if not verdicts or "unknown" in verdicts
        else "pass"
    )
    return close_verdict(candidate, required_gaps, warnings)


def closed_verdict_gaps() -> frozenset[str]:
    """Return every code a verdict that cannot close raises, the parse readers' one source."""
    return frozenset({"pass_with_warnings", "pass_with_required_gaps"})


def require_closed_verdict(
    verdict: Verdict,
    required_gaps: tuple[str, ...] = (),
    warnings: tuple[str, ...] = (),
) -> None:
    """Reject a false pass at a typed boundary."""
    if close_verdict(verdict, required_gaps, warnings) != verdict:
        raise ValueError("pass_with_warnings" if warnings else "pass_with_required_gaps")


def unconfirmed_gap(gap: str) -> bool:
    """Say whether one gap names a Lease write whose commit cannot be confirmed.

    Both forms of the code mean the same outcome: with the lane as its detail
    (`lease_commit_uncertain:<lane>`) and bare, as a caller that kept only the code.
    """
    return gap.startswith(("work_lane_lease_unknown:", "lease_commit_uncertain:")) or (
        gap == "lease_commit_uncertain"
    )


def lease_verdict(gaps: list[str] | tuple[str, ...]) -> Verdict:
    """Pass without gaps; stay unknown when every gap is an unknown outcome; otherwise block.

    A write whose commit failed is one of those outcomes: nothing is known to have landed and
    nothing is known to be missing, so it is not reported as a refusal the store made.
    """
    if not gaps:
        return "pass"
    return "unknown" if all(unconfirmed_gap(gap) for gap in gaps) else "block"
