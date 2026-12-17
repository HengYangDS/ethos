"""Compose one decision from its parts without losing a part's cause or verdict class."""

import errno
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING
from typing import NoReturn
from typing import cast

from ethos.contracts.verdict import Verdict
from ethos.contracts.verdict import close_verdict
from ethos.contracts.verdict import reduce_verdicts
from ethos.contracts.verdict import unconfirmed_gap
from ethos.normalization.coercion import string_sequence

if TYPE_CHECKING:
    from collections.abc import Iterable

# The cause codes one part keeps beside its class code; its record counts the rest.
CAUSE_LIMIT = 5
# The message one failed check carries into its result, and the mark that a longer one was cut.
MESSAGE_LIMIT = 240
CUT_MARK = "…"
# The small facts that a failed check's cause record keeps, from its leading diagnostic and itself.
_CAUSE_FACTS = ("kind", "timeout_seconds", "elapsed_seconds")
_CHECK_FACTS = ("exit_code", "duration_seconds")


@dataclass(frozen=True, slots=True)
class Outcome:
    """A verdict with every part's gaps, one bounded record per non-pass part, and a next action."""

    verdict: Verdict = "pass"
    gaps: tuple[str, ...] = ()
    causes: tuple[dict[str, object], ...] = ()
    next_action: str = ""

    @classmethod
    def of(cls, verdict: Verdict, *gaps: str, next_action: str = "") -> Outcome:
        """Declare one decision; a pass that carries gaps closes to block, as the kernel says."""
        kept = tuple(dict.fromkeys(gap for gap in gaps if gap))
        return cls(close_verdict(verdict, kept), kept, (), next_action)

    @classmethod
    def part(
        cls,
        verdict: Verdict,
        class_gap: str,
        causes: Iterable[str] = (),
        *,
        subject: str,
        facts: Mapping[str, object] | None = None,
        next_action: str = "",
    ) -> Outcome:
        """One non-pass part: its class code first, then at most `CAUSE_LIMIT` of its own codes."""
        codes = tuple(dict.fromkeys(code for code in causes if code and code != class_gap))
        gaps = (class_gap, *codes[:CAUSE_LIMIT])
        omitted = len(codes) - CAUSE_LIMIT
        record = {
            "subject": subject,
            "verdict": verdict,
            "gaps": list(gaps),
            **dict(facts or {}),
        }
        record |= {"omitted_gap_count": omitted} if omitted > 0 else {}
        return cls(close_verdict(verdict, gaps), gaps, (record,), next_action)

    def combine(self, *others: Outcome) -> Outcome:
        """Reduce the parts' verdicts, never their gaps' presence, and keep every part in order."""
        parts = (self, *others)
        verdict = reduce_verdicts(*(part.verdict for part in parts))
        return Outcome(
            verdict,
            tuple(dict.fromkeys(gap for part in parts for gap in part.gaps)),
            tuple(record for part in parts for record in part.causes),
            next(
                (
                    part.next_action
                    for part in parts
                    if part.verdict == verdict and part.next_action
                ),
                "",
            ),
        )


class OutcomeError(ValueError):
    """Carry one decision across an exception; the message stays its leading gap."""

    def __init__(
        self,
        outcome: Outcome,
        *,
        message: str = "",
        observation: Mapping[str, object] | None = None,
    ) -> None:
        super().__init__(message or next(iter(outcome.gaps), outcome.verdict))
        self.outcome = outcome
        self.observation = dict(observation or {})


def refusal(*gaps: str, verdict: Verdict = "block") -> OutcomeError:
    """Return the error that carries every gap of one refusal, ready to raise."""
    return OutcomeError(Outcome.of(verdict, *gaps))


def refuse(*gaps: str, cause: BaseException | None = None, verdict: Verdict = "block") -> NoReturn:
    """Raise the refusal that names every gap; a given cause is chained explicitly.

    Without one, the error being handled stays the refusal's context, as a plain raise keeps it.
    The verdict defaults to a block; a caller that wraps an effect whose outcome is unconfirmed
    passes `unknown`, so the wrapper never turns it into a known refusal.
    """
    if cause is None:
        raise refusal(*gaps, verdict=verdict)
    raise refusal(*gaps, verdict=verdict) from cause


def require(condition: object, *gaps: str) -> None:
    """Refuse with the gaps unless the condition holds."""
    if not condition:
        raise refusal(*gaps)


def present[T](value: T | None, *gaps: str) -> T:
    """Return a value the caller requires, or raise the refusal that names why it is absent."""
    if value is None:
        raise refusal(*gaps)
    return value


def instance[T](value: object, kind: type[T], *gaps: str) -> T:
    """Return a value of the kind the caller requires, or raise the refusal that names the gaps."""
    if not isinstance(value, kind):
        raise refusal(*gaps)
    return value


def outcome_of(error: BaseException, *, fallback: str = "") -> Outcome:
    """Read the decision an error carries, or one blocking gap for any other error."""
    if isinstance(error, OutcomeError):
        return error.outcome
    return Outcome.of("block", str(error).strip() or fallback or type(error).__name__)


def error_verdict(error: BaseException) -> Verdict:
    """Read the verdict an error gives its own effect: an unconfirmed write or a block.

    A declared `unknown` leads, and so does any gap naming a Lease write whose commit failed:
    one unconfirmed write makes the effect's fate unread, whatever else the error names, so an
    uncertain commit is never reported as a known refusal. The result is never a pass: an error
    that carries no gap still reports a block.
    """
    outcome = outcome_of(error)
    if outcome.verdict == "unknown" or any(unconfirmed_gap(gap) for gap in outcome.gaps):
        return "unknown"
    return "block"


def refused_gaps(error: BaseException) -> tuple[str, ...]:
    """Return the gaps a refusal carries, and never none: one without a gap is named by its class.

    A result that takes its verdict from its gaps would read a refusal without one as a pass.
    """
    return outcome_of(error).gaps or (type(error).__name__,)


def os_error_gap(code: str, error: OSError) -> str:
    """Name an operating system error under a registered code by its errno name.

    Its message holds a path, which no result prints; an error without a known number is the
    code alone.
    """
    name = errno.errorcode.get(error.errno or 0)
    return f"{code}:{name}" if name else code


def check_message(leading: Mapping[str, object], own: Mapping[str, object]) -> str:
    """Read a failed check's own message: its error, else its first non-empty stderr line."""
    error = leading.get("error")
    if isinstance(error, str) and error.strip():
        return _cut(" ".join(error.split()))
    return _cut(_first_line(leading.get("stderr")) or _first_line(own.get("stderr")))


def _first_line(stderr: object) -> str:
    return next(
        (text for text in (" ".join(line.split()) for line in _lines(stderr)) if text),
        "",
    )


def _lines(stderr: object) -> tuple[str, ...]:
    return tuple(stderr.splitlines()) if isinstance(stderr, str) else ()


def _cut(message: str) -> str:
    """Bound one message, marking what it left out so a reader knows the stream is longer."""
    return message if len(message) <= MESSAGE_LIMIT else message[:MESSAGE_LIMIT] + CUT_MARK


def _check_facts(leading: Mapping[str, object], check: Mapping[str, object]) -> dict[str, object]:
    """The small facts one failed check's record keeps, its own message among them."""
    facts = {key: leading[key] for key in _CAUSE_FACTS if leading.get(key) is not None}
    facts |= {key: check[key] for key in _CHECK_FACTS if check.get(key) is not None}
    if message := check_message(leading, check):
        facts["message"] = message
    return facts


def gate_outcome(checks: Iterable[Mapping[str, object]]) -> Outcome:
    """One part per executed non-pass check: its class code first, then its diagnostics' gaps."""
    parts = []
    for check in checks:
        verdict = cast("Verdict", check["verdict"])
        if verdict == "pass":
            continue
        gate = str(check["action_id"])
        listed = check.get("diagnostics")
        diagnostics = (
            [item for item in listed or () if isinstance(item, Mapping)]
            if isinstance(listed, list | tuple)
            else []
        )
        leading = next((item for item in diagnostics if item.get("kind")), {})
        parts.append(
            Outcome.part(
                verdict,
                f"gate_failed:{gate}" if verdict == "block" else f"gate_unknown:{gate}",
                (gap for item in diagnostics for gap in string_sequence(item.get("required_gaps"))),
                subject=gate,
                facts=_check_facts(leading, check),
            )
        )
    return Outcome().combine(*parts)
