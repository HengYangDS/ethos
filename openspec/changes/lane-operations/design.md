# Design

## Context

See [proposal.md](proposal.md) for motivation. Two gaps of lane retirement remain open, both
met on 2026-12-23 in governed repositories:

- An absorbed topic branch whose Lease row has expired blocks `ethos lane retire absorbed-ref`
  with `absorbed_ref_lease_expired`, so the ref cannot be deleted. Linked retirement already
  revokes an expired exact Lease row as its last effect (repository-governance: "absent or
  expired Lease does not resurrect history"); absorbed retirement has no such step.
- An expired Lease row whose Work Lane ref no longer exists has no command that clears it.

The proposal's earlier refusal-continuation rows (the six gaps met on 2026-11-14 and 2026-11-15,
the two met on 2026-11-18) are not changed by this design; they stay with the proposal for a
later Change of their own.

The proposal already carried these rows when DR-0040
(`docs/decisions/dr-0040-scope-cut-to-rows-with-work.md`) and DR-0048
(`docs/decisions/dr-0048-gate-keeps-the-rows-under-work.md`) kept them for the lane with work.

## Goals / Non-Goals

**Goals:**

- Absorbed-ref retirement accepts a missing or an expired Lease row, re-observes that exact row
  at effect time, and revokes an expired row after the ref deletion.
- One explicit lease verb, `ethos lane lease revoke`, deletes one exact expired Lease row whose
  Work Lane ref is absent, from the accepted root.

**Non-Goals:**

- Releasing a valid Lease, moving a Lease to another holder, or clearing a row whose branch still
  exists; those stay with takeover, rebind and the retirement commands.
- Repairing the historical callers that left the rows behind.

## Decisions

**D1. An expired Lease row is revoked as the last effect of absorbed-ref retirement.** The
preview admits `missing` and `expired` rows and refuses `valid` and `unknown` with the existing
`absorbed_ref_lease_<state>` gap. At apply, the effect-time drift check re-observes the row and
requires the same expired generation (holder reference, generation, expiry); any other state
blocks with `absorbed_ref_lease_drift`. After the ref deletion the exact expired row is revoked,
then the postcondition reads the Lease state as missing. The order mirrors linked retirement: a
failed revocation leaves the row for the next attempt instead of losing it before the ref moves.
Alternative considered: revoking the row in the preview-owned admission before the Git effect;
rejected because a refused deletion would then have destroyed the row first.

**D2. A dedicated verb clears an expired row whose ref is absent.** `ethos lane lease revoke`
takes the four Lease coordinates (`--branch`, `--holder-ref`, `--generation`, `--expires-at`),
previews or applies by exact compare, and requires the accepted root. Its gaps are the existing
Lease codes where they fit: `work_lane_missing_lease:<branch>`, `work_lane_lease_unknown:<branch>`,
`lease_not_expired:<branch>`, `lease_generation_stale:<branch>`, plus two new codes,
`lease_revoke_ref_present:<branch>` when the branch still exists and
`lease_revoke_requires_accepted_root` from another root. Apply deletes only that exact row and
its binding through the existing `revoke_lease` owner; no ref, worktree or other row is touched.
Alternative considered: extending `ethos lane retire absorbed-ref` to an absent ref; rejected
because there is no absorbed ref to retire and the command is bound to accepted ancestry of a
ref, not to a leftover row.

**D3. One row per invocation.** The verb names one exact generation so the compare-and-swap stays
complete; a caller with several rows runs it once per row or calls it from a loop.

## Risks / Trade-offs

- [A lease is renewed between the absorbed-ref preview and apply] → the drift check blocks on
  `absorbed_ref_lease_drift` before the ref is deleted.
- [Revocation fails after the ref deletion] → the result blocks; the expired row remains and
  `ethos lane lease revoke` clears it on the accepted root.
- [The new verb is used on a live lane] → `lease_not_expired` and `lease_revoke_ref_present`
  refuse before any mutation.

## Migration Plan

No data migration. The two repositories carrying leftover rows run `ethos lane lease revoke`
once per row after this Change lands; the ETHOS absorbed branch retires through the updated
`absorbed-ref` path.
