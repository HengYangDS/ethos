# Proposal

## Why

`tests/architecture/test_parallel_implementations.py` refuses two test helpers that carry the same
function body. The rule exists so that a behaviour the suite exercises has one implementation to
maintain rather than a copy per file. The lane this Change follows, `lane-write-lease-holder`,
added two such copies, and the check fails on its head with exactly those two groups:

- `tests/unit/lanes/lease/test_lease_storage.py:47:_takeover` and
  `tests/unit/lanes/lease/test_takeover_binding_boundaries.py:19:_takeover` build the same
  reviewer-authorized takeover request of a fixed target.
- `tests/unit/lanes/lease/test_reacquisition.py:274:locked` and
  `tests/unit/lanes/lease/test_rebind.py:212:refuse` raise the same store failure, a
  `sqlite3.OperationalError` whose message carries a path.

Run on the lane head `f2cb5b44f`, the check reports 1 failed and 3 passed; on `dev` at
`be26a4e64` the same check reports 4 passed. Both copies are therefore new in the lane, and the
repair belongs to the lane rather than to a product rule.

## What Changes

- `_takeover` stays once, in `tests/support/lifecycle_cases.py`, beside the
  `takeover_request` it wraps; the file that imports it no longer defines its own copy.
- The store failure both refused-write tests raise becomes one fixture helper in the same shared
  module, and both tests use it.
- No product code, no requirement and no test assertion changes: the two tests keep the exact
  message their refusal drops and the exact diagnostics they assert.
- Acceptance: `pytest tests/architecture/test_parallel_implementations.py` passes, and the two
  units that use the shared helpers still pass.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes. The check that refused the two copies already states the rule.

## Impact

- Two new helper definitions in `tests/support/lifecycle_cases.py`; four test files lose a local
  copy each or import the shared one.
- Nothing outside the test tree. The decision-density baseline and the architecture check's own
  rules stay as they are.
