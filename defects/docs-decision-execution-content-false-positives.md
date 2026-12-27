---
title: >-
  The documentation rule reads log lines and plain English in a decision record as commands
state: "closed"
since: "v0.3.0-beta.1"
workaround: >-
  In a decision record, write the sentence in words without a code span or a quoted phrase that
  starts with a command word.
---

`docs_decision_execution_content` reports `inline_invocation` for text that is not a command. In
one repository's decision records a backticked DolphinDB log line
(`Tiered store : path : //data/cold, store type : DISK`) was read as an invocation because
`command_invocation` returned `None`, and plain English such as `read "…"` and
`; the 45-day-old …` was read as an invocation. This is the same rule and family as
[decision-record-prose-read-as-command](decision-record-prose-read-as-command.md) and
[code-span-read-as-command-line](code-span-read-as-command-line.md); a refusal should follow only
a confident invocation, or the heuristic should be narrowed.

Reported by di-effect on 2026-12-27 while recording DR-0085 and DR-0086 (evidence
`build/evidence/retrospective/2026-12-27-deep-retrospective.md` Part 1 and Part 2,
`build/evidence/dolphindb-tiered-auto-cluster/`).

Closed on 2026-12-28 by Change `di-effect-feedback-fixes`: the rule refuses only a confident
invocation. An option flag must be shaped like `-x` or `--name`, a path operand has no whitespace,
and a code span whose `command_invocation` is unresolved (`None`) is not a violation.
