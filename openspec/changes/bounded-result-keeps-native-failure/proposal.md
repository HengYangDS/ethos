# Proposal

## Why

On 2026-12-04 a land attempt in this repository was blocked with
`accepted_update.stderr: "git_effect_cas_rejected"` — the name ETHOS gives every nonzero
`git update-ref` exit (`src/ethos/adapters/repo/git_effects.py:295`). The native command's own
stderr, the reference-transaction hook's JSON naming
`write_admission_not_armed:runtime_build_stale`, was not in the result an agent reads.

Facts from that failure's payload:

- The full result was 65,014 bytes against the 16 KiB default budget.
- `bound.partial` named `accepted_update`; the entry was reduced to its scalar fields.
- The full result, with `process_failure.observation.stderr`, was written to `bound.detail`.

`apply_payload_budget` (`src/ethos/result.py:194`) keeps a large mapping's scalar fields and moves
its nested detail behind the digest-bound artifact. `process_failure` is exactly such a nested
mapping, so the one field that explains a native failure is the one the reader loses. The detail
artifact makes the evidence recoverable, but a reader has to know to open it, and the name left
inline points at the wrong cause: diagnosing this case took a dedicated investigation with a
controlled reproduction.

## What Changes

- When a bounded result keeps an entry that carries a native process failure — nested in the
  entry or as the entry itself — it keeps an inline excerpt: the failure's code, reason, command
  and first 20 output lines, with a count of omitted lines.
- The complete failure stays in `bound.detail`; the excerpt is a bounded view of the same text.
- One rule in `apply_payload_budget` covers every command that records a process failure, not
  only land.

Not breaking: the wire fields, `bound` and `expand_result` keep their shapes. An entry that
previously kept only scalar fields now also carries a bounded `process_failure`, which the full
result already carried.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: one added requirement states that a bounded result keeps the identifying
  fields and first output lines of a native process failure it carried, and keeps the complete
  failure in detail.

## Impact

- Product: `src/ethos/result.py` (`apply_payload_budget` and one excerpt helper).
- Spec: `openspec/specs/command-plane/spec.md`, one added requirement.
- Defect record: `defects/bounded-result-drops-native-failure.md`.
- Every command whose result exceeds its budget gains the excerpt; no command changes what it
  reports when the result fits.
