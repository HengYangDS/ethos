# Read the candidate fresh while a full proof waits for its slot

## Why

A full proof waiting at `proof_admission_waiting` checks `candidate_current` before each poll,
but inside one invocation the check's `git rev-parse --verify` of `refs/heads/candidate/dev` is
served from the invocation's shared read cache (`invocation_facts.declared_read_shape` returns
`"ref"`). The wait loop runs no Git command that ends the sharing generation, so every poll
returns the first value read: when another lane lands and the candidate moves, the proof never
raises `candidate_base_stale` and runs its heavy gates on a stale head
(`defects/proof-slot-wait-misses-a-moved-candidate.md`; observed 2026-12-13, a 1815.6 s wait
while the candidate moved to `3a0caa8b4`). The cost is a host slot held for a proof that cannot
land.

## What Changes

- `candidate_current` reads `refs/heads/candidate/dev^{commit}` without the invocation's shared
  read, so the staleness check sees the ref as another process left it and the proof refuses with
  `candidate_base_stale` before it takes the slot or starts a gate.
- One regression inside `invocation_scope()` moves the candidate between two calls of the closure
  and asserts the second call reports the head stale.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes. The staleness rule the proof-slot capability states keeps its
meaning; only the read behind it becomes fresh.

## Impact

`src/ethos/adapters/gates/proof_slot.py` and `tests/unit/gates/test_proof_slot.py`. No gap code,
no wire change, no schema change.
