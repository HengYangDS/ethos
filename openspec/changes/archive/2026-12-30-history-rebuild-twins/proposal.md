# Proposal

## Why

A history rebuild re-creates each original object and records one pair from original to rebuilt
image. Two distinct originals can rebuild to the same image: when their rebuilt payloads are
identical after the rewrite, `write_rewrite` signs that payload once and both originals map to
one rebuilt object. aigw-cli's rebuild reached this with 4,389 pairs and the apply refused it
by the injectivity clause of `_require_conserved` (`len(set(pairs.values())) == len(pairs)`),
although every pair was conserved. The owner's 2026-12-29 ruling accepts many-to-one pairs and
asks the base to support them.

## What Changes

- The apply's pair conservation accepts many originals mapping to one rebuilt object: every
  pair stays conserved, and the originals that share an image carry equivalent rebuilt payloads
  (which per-pair conservation already proves). The injectivity clause is removed.
- Rebuild readiness reports the count of merged twins (rebuilt objects with more than one
  original) in its preview before any write.
- A reader asking for the original of a rebuilt object shared by several originals receives a
  deterministic one, the smallest original ID, and the relation keeps the full mapping.
- No breaking change for users; a rebuild that was refused now applies.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: the requirement "Readers verify a rebuild without the key" admits
  many-to-one pairs.

## Impact

`src/ethos/adapters/repo/commit/rebuild/verification.py` (`_require_conserved`),
`rebuild/readiness.py` (preview report), `adapters/repo/commit/repaired.py`
(`_rebuilt_relation`), and their tests. No configuration, dependency or interface change.
