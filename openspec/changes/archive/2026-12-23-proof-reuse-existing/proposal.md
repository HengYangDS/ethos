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
  Attestation as proven and runs no gate; no second proof is recorded. It asks again when it holds
  the proof slot and before it records, and only while the worktree and the index equal the commit.
- When admission reports the HEAD's current proofs as `contradiction`, an executed proof reports
  that contradiction, names a new commit as the way out and records nothing.
- The accepted rule on input keys now speaks of the gates whose results a run records, since an
  admitted proof can answer a run before its gates or before it records them.
- Superseded retirement from the accepted root reads the proof as publication does, since a run
  there no longer records another. It refuses with every reason that admission gives. Since those
  reasons are now printed whole, an unreadable dependency-audit input is named by its error and no
  longer by its host path.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: an executed proof reuses an admitted proof of its exact HEAD, and a
  HEAD whose current proofs contradict stops another proof.
- `quality`: input keys belong to the gates whose results a run records.

## Impact

The proof operation, its reuse and report modules, the remedy of `contradiction`, superseded lane
retirement, their tests, the
command-plane and gate-runner documents and `CHANGELOG.md`.
