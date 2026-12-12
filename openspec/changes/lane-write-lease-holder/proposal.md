# Proposal

## Why

A Work Lane admits writes by comparing the caller-declared actor string with the
Lease's `holder_ref` (`src/ethos/adapters/mutation/lane_lifecycle/change_overlay.py`,
`lease_actor_mismatch`), and the actor is whatever the caller puts in
`ETHOS_ACTOR`. Knowing another session's ref therefore grants that session's full
write authority. On 2026-12-11 between 20:55 and 21:08 one session passed another
session's ref into a lane it held and committed the holder's uncommitted Change in
it; both sessions then queued proof tickets for the same lane. The lane is the
entry for every governed write, so an identity that only proves a string was
copied defeats the coordination the Lease exists to provide.

## What Changes

- A lane write is admitted only to the process that holds the Lease, not to any
  caller that presents the holder's ref. **BREAKING**: agents and scripts that
  currently pass another session's `holder_ref` (or fabricate one) stop being
  admitted; the holder must present evidence only its own process can obtain.
- `lane start` and `lane handoff transfer` mint that evidence together with the
  Lease generation and record what verifies it, so a holder is established once
  and survives a handoff without a shared string.
- Refusal names the missing or mismatched evidence and the exact transfer
  operation that would have made the caller the holder, instead of only
  `lease_actor_mismatch`.
- The Lease record keeps naming one concrete holder and generation; the new
  binding is evidence attached to that holder, not a second identity.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: the Lease holder scenarios of the Work Lane
  Coordination Read Model, and the prewrite/transition identity basis in
  Repository Transition Decision Basis, change from a caller-declared ref to a
  holder-bound proof of the holding process.

## Impact

- `src/ethos/adapters/mutation/lane_lifecycle/` (prewrite admission, start and
  handoff), `src/ethos/adapters/actor.py`, and the lane operation contracts.
- The Lease record schema gains its binding field through the existing versioned
  local-state evolution path.
- CLI behavior of `lane prewrite`, `lane start`, `lane handoff transfer`, and any
  operator or agent workflow that supplies `--actor`/`ETHOS_ACTOR` on another
  session's behalf.
- Tests for the current string-equality admission and for every holder path.

## Out of Scope

- Distributed or provider-side fencing of Leases: the binding is local-process
  evidence and claims nothing beyond it.
- Same-user adversarial bypass of the local boundary, which the transition
  decision basis already reports as unproved.
- Coordination read-model behavior unrelated to the holder identity.
