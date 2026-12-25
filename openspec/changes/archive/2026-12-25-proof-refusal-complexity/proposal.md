# Proposal

## Why

The full proof at `6a0f528d6` ran all 34 gates: 30 passed, and the behavior gate's
`tests/architecture/test_decision_density.py` refused `operation.py::_prove` as grown from its
pinned complexity 24 to 29. The refusal's new `data.remediation` and the combined refusal
construction added branches to one long function.

## What Changes

- `refusal_result` in `ethos.application.proof.report` builds the refusal of a proof that does not
  reach its plan; `_prove` calls it. `_prove` measures 23, and the baseline pin for it is lowered
  to 23.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the change moves one branch into a named helper and lowers a pin to the measured value.

## Impact

`src/ethos/application/proof/operation.py`, `src/ethos/application/proof/report.py` and
`tests/fixtures/decision-density-baseline.json`.
