+++
title = "A bounded result drops the native stderr that explains a failure"
state = "closed"
since = "v0.2.0-alpha.5"
fixed_in = "v0.2.0-beta.14"
workaround = "Read the full result named by `bound.detail`; its entries keep `process_failure`."
+++

Found on 2026-12-04 while diagnosing a blocked land in this repository. The bounded result
reported `accepted_update.stderr: "git_effect_cas_rejected"`, the name ETHOS gives every nonzero
`git update-ref` exit. The hook's own stderr — `write_admission_not_armed:runtime_build_stale` —
was in the full result's `process_failure.observation.stderr` and survived only in the detail
artifact named by `bound`, so the inline report pointed at the wrong cause and the diagnosis took
a controlled reproduction.

The loss is in `apply_payload_budget` (`src/ethos/result.py`): a mapping over 1 KiB is kept as its
scalar fields, and a nested `process_failure` is nested detail, so it moves behind detail with the
rest. Every command that records a native process failure is affected the same way whenever its
result exceeds the budget.

Repair: the Change `bounded-result-keeps-native-failure` keeps a bounded excerpt inline. The entry
closes when that Change lands and a release carries it.

Closed by 0.2.0-beta.14. Read at the release head: a bounded result keeps an inline excerpt of each entry's `process_failure` — its code, reason, command and first 20 output lines with the count left out — through `_failure_excerpt` in `src/ethos/result.py`, where `apply_payload_budget` attaches it whether the failure sits at the entry or under `bound.detail`.
