# Proposal

## Why

After the archive of `proof-refusal-complexity`, the readiness precheck refused the typing gate
with `ty_zero_tolerance_violation:1`: `refusal_result` took `audit_verdict` as `str`, while
`EthosResult.verdict` accepts only `Verdict` (`Literal["pass", "block", "unknown"]`). Inline in
`_prove`, the value came from `report_verdict`, whose return type is `Verdict`.

## What Changes

- `refusal_result` annotates `audit_verdict` as `Verdict`; no runtime change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: a type annotation only.

## Impact

`src/ethos/application/proof/report.py`.
