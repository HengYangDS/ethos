# Proposal

## Why

Three product defects were reported on 2026-12-26 by governed repositories, and the defects
register holds no entry for them:

- On `web-ingestion-benchmark`, `ethos lane restore-accepted` and `ethos publish --retire` fail
  with `signature_repair_source_coordinates_mismatch` while re-validating a 2026-10-14
  signature-repair Attestation whose accepted branch was named `accepted/controlled-web-ingestion`;
  the recovery path of the closed defect `accepted-ref-no-recovery-to-attested-head` is therefore
  blocked and the hook refuses backward moves. The open entry `history-repair-source-pruned`
  names the same gap code for another cause (a pruned source commit).
- On `di-effect`, `ethos lane retire landed` refuses an expired Lease row of the older holder-ref
  spelling, which has no binding, with `lease_binding_missing`; `lease rebind` refuses it by
  design and only a takeover with an authorization Attestation retired the lane.
- The help of `ethos lane retire landed` lists `--authorize`, which the preview operation refuses
  with `command_field_refused:authorize`.

Each is a report of a defect in the released 0.3.0-beta.1; recording it keeps the register the
release reads complete.

## What Changes

- Three defect entries under `defects/`, in the YAML-header form of D-55:
  `signature-repair-coordinates-legacy-branch.md`,
  `expired-unbound-lease-blocks-landed-retirement.md` and
  `retire-landed-authorize-preview-refused.md`.
- `defects/history-repair-source-pruned.md` gains a sentence naming the new entry as the same
  gap code from another cause.
- No product, test, contract or schema change. The entries record the defects; fixing them is a
  later Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Defect entries are records, not spec-level behavior; `skip_specs: true` applies.

## Impact

`defects/` only. No code, test, declaration or generated artifact changes.
