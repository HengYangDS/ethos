---
title: "An expired Lease row without a binding blocks a landed lane's retirement"
state: "open"
since: "v0.3.0-beta.1"
workaround: >-
  Record a lane-resolution:takeover authorization Attestation for the row, apply
  `ethos lane lease takeover`, then `ethos lane retire landed --authorize --apply`.
---

`ethos lane retire landed` refuses a landed, quiescent lane whose expired Lease row has the older
holder-ref spelling without the `local_` prefix (no `holder_binding`) with `lease_binding_missing`.
`holder_gaps` in `src/ethos/adapters/mutation/lane_retirement/effects.py` calls `lease_holder_gaps`
for the `valid` and `expired` lease states alike, so the binding comparison runs on an expired row;
`ethos lane lease rebind` refuses the row with `lease_rebind_ref_not_own_session` by design (the
label does not name the caller's own session), and only a takeover with an authorization
Attestation replaces it. Absorbed and linked retirement revoke an expired exact Lease row as their
last effect; `retire landed` cannot revoke an expired row whose binding it cannot compare.

Measured on `di-effect` on 2026-12-26: lane `work/20261225-lake-prefix-isolation-gate` was landed
at `96a346224`, its worktree clean and unused, the Lease generation 2 with holder ref
`agent:claude:session:bda238fd-…` expired at `2026-12-26T04:38:33Z`. The lane retired only after
a `lane-resolution:takeover` authorization Attestation (`source_state: quiesced`), `lane lease
takeover --apply` (generation 3, with a binding) and `lane retire landed --authorize --apply`.
Reported by session `DR-0060 prefix isolation gate DR-0070`; evidence under `di-effect`'s
`build/evidence/lake-prefix-isolation-gate-retire/`.
