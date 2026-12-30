# Design

## Context

See `proposal.md` - Why. The rebuild writes each changed object once
(`rebuild/objects.py::write_rewrite`): a commit's payload is its renamed header plus its message,
and `signed_once` returns the same new ID for the same payload, so two originals whose rebuilt
payloads are identical map to one new object. `verification.py::_require_conserved` refused that
mapping with `rebuild_pair_not_conserved` through its injectivity clause
(`len(set(pairs.values())) == len(pairs)`). `repaired.py::_rebuilt_relation` looked up the
original of a new object with `next(...)`, whose result depends on pair order.

## Goals / Non-Goals

Goals: accept many-to-one pairs when each pair is conserved; show the merged-twin count before
any write; make the reader's choice deterministic.

Non-Goals: changing which originals a rebuild maps (the rewrite stays as it is); changing the
record, attestation or mapping shapes; the `land --retag` identity and batch-verification
defects, which have their own Change.

## Decisions

- **Per-pair conservation is the whole condition.** Every pair is checked as before: its renamed
  header lines equal the new object's lines. Two originals that share a new therefore carry the
  same rebuilt lines, so payload equivalence follows without a second check. The injectivity
  clause is removed from `_require_conserved`; `rebuild_pair_not_conserved` stays for a pair that
  is not conserved.
- **The twin count is derived from the planned rewrite.** Readiness computes `named` (old to new
  for every rewritten object) in `_planned`; the report adds `"merged_twins"` as the number of
  new IDs with more than one original. It writes nothing and names no value, as the readiness
  report requires. Alternative: a separate gap — rejected because twins are valid, not a refusal.
- **The reader's original is the smallest ID.** `_rebuilt_relation` selects `min` of the originals
  that map to the new ID; `mapping` already holds every pair, so no shape changes. Alternative:
  returning all originals under `old` — rejected because `old` is a single coordinate that
  `repaired_object_provenance` compares.

## Risks / Trade-offs

- [A consumer assumes `pairs` is injective] -> the only reverse lookups are `_rebuilt_relation`
  (made deterministic here) and `require_conserved`'s `_images`, which maps each old to its new
  and compares `image.setdefault(old, new) == new` per old, never per new; checked in tests.
- [A ref pair's new collides with another ref's new] -> refs hold distinct old values and the
  header kind differs between commits and tags, so the signed payload differs; unchanged.

## Migration Plan

None: the record, result and mapping formats are unchanged. A rebuild refused before now
applies.
