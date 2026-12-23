# Proposal

## Why

`ethos prove --full --execute` never reads the proof the repository already admits for its HEAD:
it runs every gate again and records a second `proof:execution` Attestation under the invoking
session's verifier. Admission reads two current proofs of one HEAD that differ in verifier as
`contradiction`, and a head-lived proof has no release verb, so the second proof blocks every
repository transition at that HEAD until the HEAD moves. A governed repository met this on
2026-12-22, where a publishing session's proof beside the keeper session's proof refused
`ethos publish` with `contradiction`.

## What Changes

- An executed proof first asks proof admission for its exact HEAD. When a current admitted proof
  binds the same Commitment and policy as the plan this run compiled, the result reports that
  Attestation as proven and runs no gate; no second proof is recorded.
- When admission reports the HEAD's current proofs as `contradiction`, an executed proof reports
  that contradiction and records nothing.
- A `repository-governance` spec delta states both behaviors.
- The Unreleased entry gains a Fixed line.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: an executed proof reuses an admitted proof of its exact HEAD, and a
  HEAD whose current proofs contradict stops another proof.

## Impact

`src/ethos/application/proof/operation.py`, `tests/unit/application/test_proof_operation.py`, the
`repository-governance` spec delta and `CHANGELOG.md`.
