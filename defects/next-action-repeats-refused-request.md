---
title: "Three refusals name the refused request, or nothing, as their next action"
state: "open"
since: "v0.2.0-beta.11"
workaround: "Read the result's `required_gaps` for the cause."
---

Three results name as their next action the request that was just refused, or none:
`ethos adopt --select-runtime` where the refused selection carries no repair, a refused rename or
recovery of a retained topic under `ethos lane repair-paradigm`, and a failed source-format gate
inside a proof, whose next action is `ethos plan --changed --json` where the command form names the
format apply. Read the result's `required_gaps` for the cause.

A fourth instance, measured 2026-12-11 under 0.2.0-beta.14: a proof blocked for
`quality_obligation_unproven:behavior` answered `ethos plan --changed --json`, and that command on
the same head returned `state: no_changes` with no gap. The mechanism is `_proof_next_action`'s
fallback in `application/proof/operation.py`, reached whenever no remediation row matches a gap;
no row matched a quality gap. A row for `quality_obligation_unproven:<axis>` now answers that
instance, and the fallback keeps its other callers.
